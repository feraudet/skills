"""Listes de la vue interne : un fichier JSON écrit par un outil du projet (2026-10-12).

Format : {"genere": "AAAA-MM-JJ HH:MM", "elements": [{titre, lien, etat, meta, groupe}]}.
Le skill ne lance aucune commande : il lit ce fichier, dans le repo, sans suivre de lien qui en sort.
"""
import json
import re
from pathlib import Path

TAILLE_MAX = 1_000_000
ELEMENTS_MAX = 500
_HTTP = re.compile(r"https?://", re.IGNORECASE)


def _texte(valeur) -> str | None:
    return valeur.strip()[:300] or None if isinstance(valeur, str) else None


def _element(brut) -> dict | None:
    if not isinstance(brut, dict) or not _texte(brut.get("titre")):
        return None
    lien = _texte(brut.get("lien"))
    return {"titre": _texte(brut["titre"]), "lien": lien if lien and _HTTP.match(lien) else None,
            "etat": _texte(brut.get("etat")), "meta": _texte(brut.get("meta")),
            "groupe": _texte(brut.get("groupe"))}


def _lire(racine: Path, fichier: str):
    chemin = (racine / fichier).resolve()
    if not chemin.is_relative_to(racine.resolve()) or not chemin.is_file():
        raise ValueError("fichier absent")
    if chemin.stat().st_size > TAILLE_MAX:
        raise ValueError("fichier de plus de 1 Mo")
    brut = json.loads(chemin.read_text(encoding="utf-8"))
    if not isinstance(brut, dict) or not isinstance(brut.get("elements"), list):
        raise ValueError("un objet avec une liste « elements » est attendu")
    return brut


def lire_listes(racine: Path, listes: list[dict]) -> tuple[list[dict], list[str]]:
    """Une entrée par liste du yaml, et les avertissements des fichiers absents ou illisibles."""
    resultat, avertissements = [], []
    for l in listes:
        try:
            brut = _lire(Path(racine), l["fichier"])
        except (OSError, ValueError) as e:  # json.JSONDecodeError hérite de ValueError
            avertissements.append(f"Liste « {l['titre']} » non lue : {l['fichier']} ({str(e)[:80]})")
            brut = {"elements": []}
        elements = [e for e in map(_element, brut["elements"][:ELEMENTS_MAX]) if e]
        resultat.append({"id": l["id"], "titre": l["titre"], "genere": _texte(brut.get("genere")),
                         "elements": elements})
    return resultat, avertissements
