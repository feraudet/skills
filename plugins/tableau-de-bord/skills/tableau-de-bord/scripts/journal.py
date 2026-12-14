#!/usr/bin/env python3
"""Ajoute une action hors git au journal du projet, puis régénère le tableau de bord."""
import argparse
import json
import os
import subprocess
import sys
import tempfile
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from tdb.config import DOMAINE_POINTS_OUVERTS, ErreurConfig, charger_config  # noqa: E402
from tdb.fil import chemin_journal, date_valide, lien_valide  # noqa: E402


def _ecrire_atomique(fichier: Path, texte: str) -> None:
    """Écrit dans un fichier temporaire voisin, puis le renomme : jamais de journal à moitié écrit."""
    fichier.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".journal-", suffix=".tmp", dir=fichier.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(texte)
        os.replace(tmp, fichier)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise


def _racine() -> Path | None:
    res = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    return Path(res.stdout.strip()) if res.returncode == 0 and res.stdout.strip() else None


def _journal_brut(fichier: Path) -> list:
    """Le journal tel qu'il est écrit, entrées malformées comprises : on n'y retire rien."""
    if not fichier.exists():
        return []
    brut = json.loads(fichier.read_text(encoding="utf-8"))
    if not isinstance(brut, list):
        raise ValueError("une liste JSON est attendue")
    return brut


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(prog="journal.py")
    p.add_argument("domaine")
    p.add_argument("titre")
    p.add_argument("lien", nargs="?")
    p.add_argument("--date", default=date.today().isoformat())
    p.add_argument("--public", action="store_true")
    a = p.parse_args(argv)

    racine = _racine()
    if racine is None:
        print("journal.py : pas dans un repo git", file=sys.stderr)
        return 2
    try:
        config = charger_config(racine)
    except ErreurConfig as e:
        print(f"Configuration invalide : {e}", file=sys.stderr)
        return 2
    if a.domaine not in config.domaines and a.domaine != DOMAINE_POINTS_OUVERTS:
        print(f"Domaine inconnu : {a.domaine}. Domaines : {', '.join(config.domaines)}, "
              f"et {DOMAINE_POINTS_OUVERTS} pour un point ouvert", file=sys.stderr)
        return 2

    if a.public and not config.vue_client:
        # Fail closed : notée maintenant, l'entrée partirait chez le client sans relecture
        # le jour où la vue client serait réactivée.
        print("Projet sans vue client (vue_client: false) : --public refusé, rien n'a été écrit. "
              "Relancer sans --public.", file=sys.stderr)
        return 2
    if not date_valide(a.date):
        print(f"Date invalide : {a.date} (format AAAA-MM-JJ attendu)", file=sys.stderr)
        return 2
    if a.lien is not None and not lien_valide(a.lien):
        print(f"Lien refusé : {a.lien} (une URL http:// ou https:// est attendue)", file=sys.stderr)
        return 2

    entree = {"date": a.date, "domaine": a.domaine, "titre": a.titre, "lien": a.lien}
    if a.public:
        entree["public"] = True
    fichier = chemin_journal(racine)
    try:
        journal = _journal_brut(fichier)
    except (OSError, ValueError) as e:
        print(f"{fichier} illisible ({e}) : rien n'a été écrit", file=sys.stderr)
        return 2
    if entree not in journal:
        journal.append(entree)
        _ecrire_atomique(fichier, json.dumps(journal, ensure_ascii=False, indent=2) + "\n")

    generer = Path(__file__).resolve().parent / "generer.py"
    if generer.exists():
        return subprocess.run([sys.executable, str(generer)], cwd=racine).returncode
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
