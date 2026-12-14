"""Lecture de l'historique git et classement des commits par domaine."""
import fnmatch
import subprocess
from dataclasses import dataclass
from pathlib import Path

IGNORES = (".claude/tableau-de-bord/",)


@dataclass
class Commit:
    hash: str
    date: str
    sujet: str
    fichiers: list[str]
    merge: bool


def _git(racine: Path, *args: str) -> str:
    return subprocess.run(["git", "-c", "core.quotepath=false", *args], cwd=racine, check=True, capture_output=True,
                          text=True, encoding="utf-8").stdout


def lire_commits(racine: Path, depuis: str | None) -> list[Commit]:
    if subprocess.run(["git", "rev-parse", "--verify", "-q", "HEAD"], cwd=racine,
                      capture_output=True).returncode != 0:
        return []  # repo sans commit
    sortie = _git(racine, "log", "--first-parent", "--name-only", "--date=short",
                  "--format=%x1e%H%x1f%ad%x1f%s%x1f%P")
    commits = []
    for bloc in sortie.split("\x1e")[1:]:
        entete, _, reste = bloc.partition("\n")
        h, date, sujet, parents = entete.split("\x1f")
        parents = parents.split()
        merge = len(parents) > 1
        if depuis and date < depuis:
            continue
        if merge:
            fichiers = _git(racine, "diff", "--name-only", parents[0], h).split("\n")
        else:
            fichiers = reste.split("\n")
        fichiers = [f for f in fichiers if f]
        if fichiers and all(f.startswith(IGNORES) for f in fichiers):
            continue
        commits.append(Commit(h, date, sujet, fichiers, merge))
    return commits


def classer(fichiers: list[str], regles: list[tuple[str, str]]) -> str:
    """Vote par fichier. fnmatch : `*` traverse déjà `/`, donc `**` vaut `*`."""
    voix: dict[str, int] = {}
    rang: dict[str, int] = {}
    for f in fichiers:
        for i, (motif, domaine) in enumerate(regles):
            if fnmatch.fnmatch(f, motif):
                voix[domaine] = voix.get(domaine, 0) + 1
                rang[domaine] = min(rang.get(domaine, i), i)
                break
    if not voix:
        return "Organisation"
    return min(voix, key=lambda d: (-voix[d], rang[d]))
