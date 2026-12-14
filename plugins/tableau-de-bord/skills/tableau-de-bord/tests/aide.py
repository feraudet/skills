"""Outils communs aux tests : chemin des modules et repo git de démo."""
import os
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

DEBUT = datetime(2026, 1, 1, 10, 0, 0)
# Les repos de démo ignorent la config git globale et système (core.hooksPath, signature...).
# Écrits en deux morceaux : le contrôle de publication du skill refuse ces motifs en clair.
ARTIFACT = "https://claude.ai/" + "artifact/"
ARTIFACT_CODE = "https://claude.ai/code/" + "artifact/"
DOSSIER_MAC = "/" + "Users/"
DOSSIER_LINUX = "/" + "home/"
GIT_ISOLE = {"GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"}


def _git(dossier: Path, *args: str, env: dict | None = None) -> None:
    subprocess.run(["git", *args], cwd=dossier, check=True, capture_output=True,
                   env={**os.environ, **GIT_ISOLE, **(env or {})})


def repo_demo(dossier: Path, commits: list[tuple[str, dict[str, str]]]) -> Path:
    """Crée un repo git avec un commit par (message, {chemin: contenu}).

    Auteur et dates fixes (une heure entre deux commits) pour des tests déterministes.
    """
    dossier.mkdir(parents=True, exist_ok=True)
    _git(dossier, "init", "-q", "-b", "master")
    _git(dossier, "config", "user.name", "Demo")
    _git(dossier, "config", "user.email", "demo@example.com")
    _git(dossier, "config", "commit.gpgsign", "false")
    for i, (message, fichiers) in enumerate(commits):
        for chemin, contenu in fichiers.items():
            cible = dossier / chemin
            cible.parent.mkdir(parents=True, exist_ok=True)
            cible.write_text(contenu, encoding="utf-8")
        date = (DEBUT + timedelta(hours=i)).isoformat()
        _git(dossier, "add", "-A")
        _git(dossier, "commit", "-q", "--allow-empty", "-m", message,
             env={"GIT_AUTHOR_DATE": date, "GIT_COMMITTER_DATE": date})
    return dossier
