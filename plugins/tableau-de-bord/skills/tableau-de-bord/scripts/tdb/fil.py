"""Fil des actions : commits, PR mergées et journal, fusionnés et triés."""
import json
import re
from dataclasses import dataclass
from pathlib import Path

from tdb.config import Config
from tdb.git_source import Commit, classer
from tdb.github import PR

SEUIL_TITRE = 0.6


@dataclass
class Action:
    date: str
    domaine: str
    titre: str
    lien: str | None
    source: str  # "commit", "pr" ou "journal"
    public: bool


def chemin_journal(racine: Path) -> Path:
    return Path(racine) / ".claude" / "tableau-de-bord" / "journal.json"


_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")


def date_valide(texte) -> bool:
    """AAAA-MM-JJ seulement : la date s'affiche dans les pages."""
    return isinstance(texte, str) and _DATE.fullmatch(texte) is not None


def lien_valide(lien) -> bool:
    """Un lien du journal est une URL http(s) : ni `javascript:`, ni `data:`, ni chemin local."""
    return isinstance(lien, str) and re.match(r"https?://", lien, re.I) is not None


def lire_journal(racine: Path) -> list[dict]:
    fichier = chemin_journal(racine)
    if not fichier.exists():
        return []
    try:
        brut = json.loads(fichier.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    if not isinstance(brut, list):
        return []
    entrees = []
    for e in brut:
        if not (isinstance(e, dict) and all(isinstance(e.get(c), str) for c in ("date", "domaine", "titre"))
                and date_valide(e["date"])):
            continue
        if e.get("lien") is not None and not lien_valide(e["lien"]):
            e = {**e, "lien": None}
        entrees.append(e)
    return entrees


def _mots(texte: str) -> list[str]:
    return re.findall(r"\w+", texte.lower())


def _proche(titre: str, sujet: str) -> bool:
    mots = _mots(titre)
    if not mots:
        return False
    sujet_mots = set(_mots(sujet))
    return sum(m in sujet_mots for m in mots) / len(mots) >= SEUIL_TITRE


def _merge_de(commits: list[Commit], numero: int) -> Commit | None:
    for c in commits:
        if c.sujet.startswith(f"Merge pull request #{numero} ") or c.sujet.endswith(f"(#{numero})"):
            return c
    return None


def construire_fil(commits: list[Commit], prs: list[PR], journal: list[dict], config: Config,
                   url_repo: str | None) -> list[Action]:
    restants = list(commits)
    actions: list[Action] = []

    for p in prs:
        if p.etat != "merged":
            continue
        merge = _merge_de(restants, p.numero)
        if merge:
            restants.remove(merge)
            domaine = classer(merge.fichiers, config.regles)
        else:
            domaine = "Livraison" if "Livraison" in config.domaines else config.domaines[-1]
        actions.append(Action(p.date, domaine, p.titre, p.url, "pr", domaine in config.domaines_publics))

    for entree in journal:
        for c in restants:
            if c.date == entree["date"] and _proche(entree["titre"], c.sujet):
                restants.remove(c)
                break
        actions.append(Action(entree["date"], entree["domaine"], entree["titre"], entree.get("lien"),
                              "journal", entree["domaine"] in config.domaines_publics
                              or entree.get("public") is True))

    for c in restants:
        domaine = classer(c.fichiers, config.regles)
        lien = f"{url_repo}/commit/{c.hash}" if url_repo else None
        actions.append(Action(c.date, domaine, c.sujet, lien, "commit", domaine in config.domaines_publics))

    actions.sort(key=lambda a: a.date, reverse=True)  # tri stable : l'ordre d'insertion départage
    return actions
