#!/usr/bin/env python3
"""Crée les fichiers du tableau de bord dans un projet et retire les hooks des anciennes installations.

Usage : installer.py installer <racine>
        installer.py retirer <racine>

`installer` crée le yaml, le journal et le .gitignore du dossier .claude/tableau-de-bord/.
Il ne pose plus aucun hook depuis le 17/11/2026 (/tdb met à jour à la demande) et retire
ceux d'une ancienne installation. `retirer` enlève ces anciens hooks (post-commit, l'ancien
remis en place, et entrée Stop de .claude/settings.json). Les deux sont idempotents.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))

from tdb.config import DOMAINES_DEFAUT  # noqa: E402

SKILL = Path(__file__).resolve().parent.parent
MARQUEUR = "# tableau-de-bord"
ANCIEN = "post-commit.avant-tdb"
COMMANDE_STOP = "sh ~/.claude/skills/tableau-de-bord/hooks/fin-de-tour.sh"
GITIGNORE = ["*.html", ".genere-*", ".publie-*", "erreurs.log", ".bloque-client", ".installe.json",
             ".echec-generation", ".avertit-client", ".signale-*", ".pause"]


class ErreurInstallation(Exception):
    pass


def _git(racine: Path, *args: str) -> str | None:
    res = subprocess.run(["git", *args], cwd=racine, capture_output=True, text=True)
    return res.stdout.strip() if res.returncode == 0 else None


def dossier_hooks(racine: Path) -> Path:
    """Dossier des hooks : core.hooksPath du repo s'il est réglé, sinon .git/hooks."""
    commun = _git(racine, "rev-parse", "--git-common-dir")
    if commun is None:
        raise ErreurInstallation(f"{racine} n'est pas un repo git")
    local = _git(racine, "config", "--local", "--get", "core.hooksPath")
    if local:
        dossier = (racine / Path(local).expanduser()).resolve()
        git_dir = (racine / commun).resolve()
        if dossier.is_relative_to(racine.resolve()) and not dossier.is_relative_to(git_dir):
            print(f"Attention : core.hooksPath vaut {local}, un dossier versionné du repo "
                  f"(.githooks/, .husky/...). Le hook post-commit y est posé : ne pas le commiter, "
                  f"sinon il partira chez les autres développeurs. Un outil comme husky peut aussi "
                  f"l'écraser.", file=sys.stderr)
        return dossier
    effectif = _git(racine, "config", "--get", "core.hooksPath")
    if effectif:
        print(f"Attention : core.hooksPath vaut {effectif} hors du repo, git ne lancera pas "
              f"le hook de {Path(commun) / 'hooks'}.", file=sys.stderr)
    return (racine / commun / "hooks").resolve()


def est_le_notre(hook: Path) -> bool:
    try:
        return MARQUEUR in hook.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return False


def lire_json(fichier: Path):
    try:
        return json.loads(fichier.read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise ErreurInstallation(f"{fichier} illisible ({e}) : rien n'a été modifié") from e


def ecrire_json(fichier: Path, donnees) -> None:
    fichier.parent.mkdir(parents=True, exist_ok=True)
    fichier.write_text(json.dumps(donnees, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _a_notre_entree(groupe) -> bool:
    return isinstance(groupe, dict) and any(
        isinstance(h, dict) and h.get("command") == COMMANDE_STOP for h in groupe.get("hooks") or [])


# ---------------------------------------------------------------- installer

def _fichiers_projet(racine: Path) -> list[str]:
    cree = []
    fichier_yaml = racine / ".claude" / "tableau-de-bord.yaml"
    if not fichier_yaml.exists():
        fichier_yaml.parent.mkdir(parents=True, exist_ok=True)
        defauts = {"nom": racine.name, "compte_gh": None, "domaines": list(DOMAINES_DEFAUT),
                   "domaines_publics": [], "documents_publics": [], "interdits": [],
                   "deploiements": [], "artifacts": {"interne": None, "client": None}}
        fichier_yaml.write_text(yaml.safe_dump(defauts, allow_unicode=True, sort_keys=False),
                                encoding="utf-8")
        cree.append(str(fichier_yaml))
    dossier = racine / ".claude" / "tableau-de-bord"
    dossier.mkdir(parents=True, exist_ok=True)
    journal = dossier / "journal.json"
    if not journal.exists():
        journal.write_text("[]\n", encoding="utf-8")
        cree.append(str(journal))
    _completer_gitignore(dossier / ".gitignore")
    return cree


def _completer_gitignore(fichier: Path) -> None:
    """Crée le .gitignore, ou y ajoute seulement les motifs absents : les lignes en place restent."""
    texte = fichier.read_text(encoding="utf-8") if fichier.exists() else ""
    manquants = [m for m in GITIGNORE if m not in texte.splitlines()]
    if not manquants:
        return
    if texte and not texte.endswith("\n"):
        texte += "\n"
    fichier.write_text(texte + "".join(m + "\n" for m in manquants), encoding="utf-8")


def _present(chemin: Path) -> bool:
    return chemin.exists() or chemin.is_symlink()


def installer(racine: Path) -> None:
    """Crée les fichiers du projet. Aucun hook depuis le 17/11/2026 : /tdb met à jour à la demande.
    Les hooks d'une ancienne installation sont retirés au passage."""
    racine = Path(racine).resolve()
    reglages_fichier = racine / ".claude" / "settings.json"
    if reglages_fichier.resolve() == (Path.home() / ".claude" / "settings.json").resolve():
        raise ErreurInstallation(f"{reglages_fichier} est le fichier des réglages globaux de "
                                 "Claude Code : le tableau de bord s'installe dans un projet, "
                                 "pas dans le dossier personnel")
    fichier_trace = racine / ".claude" / "tableau-de-bord" / ".installe.json"
    trace = lire_json(fichier_trace) if fichier_trace.exists() else {}
    cree = _fichiers_projet(racine)
    _retirer_hook(racine, trace)
    _retirer_stop(racine, trace)
    fichier_trace.unlink(missing_ok=True)

    for f in cree:
        print(f"Créé : {f}")
    print("Aucun hook : /tdb génère et republie le tableau de bord à la demande.")


# ---------------------------------------------------------------- retirer

def _retirer_hook(racine: Path, trace: dict) -> None:
    hook = Path(trace["hook"]) if trace.get("hook") else dossier_hooks(racine) / "post-commit"
    ancien = hook.parent / ANCIEN
    if not est_le_notre(hook):
        if _present(hook):
            print(f"{hook} n'est pas le nôtre : laissé tel quel.")
        elif _present(ancien):  # installation interrompue : l'ancien hook reprend sa place
            os.replace(ancien, hook)
            print(f"Hook git d'origine remis en place : {hook}")
        return
    if _present(ancien):
        os.replace(ancien, hook)
        print(f"Hook git d'origine remis en place : {hook}")
    else:
        hook.unlink()
        print(f"Hook git supprimé : {hook}")


def _retirer_stop(racine: Path, trace: dict) -> None:
    fichier = racine / ".claude" / "settings.json"
    if not fichier.exists():
        return
    reglages = lire_json(fichier)
    if not isinstance(reglages, dict) or not isinstance(reglages.get("hooks"), dict):
        return
    hooks = reglages["hooks"]
    stop = hooks.get("Stop")
    if not isinstance(stop, list) or not any(_a_notre_entree(g) for g in stop):
        return
    garde = []
    for groupe in stop:
        if _a_notre_entree(groupe):
            groupe["hooks"] = [h for h in groupe["hooks"]
                               if not (isinstance(h, dict) and h.get("command") == COMMANDE_STOP)]
            if not groupe["hooks"]:
                continue
        garde.append(groupe)
    hooks["Stop"] = garde
    if not garde and trace.get("stop_cree"):
        del hooks["Stop"]
    if not hooks and trace.get("hooks_cree"):
        del reglages["hooks"]
    if not reglages and trace.get("settings_cree"):
        fichier.unlink()
        print(f"Supprimé : {fichier}")
    else:
        ecrire_json(fichier, reglages)
        print(f"Hook Stop retiré de {fichier}")


def retirer(racine: Path) -> None:
    racine = Path(racine).resolve()
    dossier = racine / ".claude" / "tableau-de-bord"
    fichier_trace = dossier / ".installe.json"
    trace = lire_json(fichier_trace) if fichier_trace.exists() else {}
    _retirer_hook(racine, trace)
    _retirer_stop(racine, trace)
    fichier_trace.unlink(missing_ok=True)
    print(f"Laissés en place, car versionnés : {racine / '.claude' / 'tableau-de-bord.yaml'} "
          f"et {dossier / 'journal.json'}.")


def main(argv: list[str]) -> int:
    if len(argv) != 2 or argv[0] not in ("installer", "retirer"):
        print("Usage : installer.py installer|retirer <racine>", file=sys.stderr)
        return 2
    try:
        (installer if argv[0] == "installer" else retirer)(Path(argv[1]))
    except ErreurInstallation as e:
        print(f"installer.py : {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
