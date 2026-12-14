"""Empreintes des pages : savoir si une page a changé depuis sa dernière publication.

`.genere-<vue>` contient l'empreinte de la dernière page écrite, `.publie-<vue>` celle de la
dernière page publiée. L'empreinte ignore la date de génération.
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

VUES = ("interne", "client", "live")
_GENERE = re.compile(r'"genere": "[^"]*"')


def empreinte(html: str) -> str:
    return hashlib.sha256(_GENERE.sub('"genere": ""', html).encode("utf-8")).hexdigest()


def empreinte_live(live: dict) -> str:
    """Empreinte du bloc `live` sans son `url` : publier l'Artifact ne doit pas le rendre périmé."""
    sans_url = {k: v for k, v in live.items() if k != "url"}
    brut = json.dumps(sans_url, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(brut.encode("utf-8")).hexdigest()


def _lire(fichier: Path) -> str | None:
    try:
        return fichier.read_text(encoding="utf-8").strip()
    except OSError:
        return None


def client_publiable(dossier: Path) -> bool:
    """Fail closed : la page client n'est publiable que si la dernière génération a réussi,
    sans blocage, et si `client.html` est bien la page contrôlée (même empreinte)."""
    dossier = Path(dossier)
    if (dossier / ".bloque-client").exists() or (dossier / ".echec-generation").exists():
        return False
    genere = _lire(dossier / ".genere-client")
    try:
        page = (dossier / "client.html").read_text(encoding="utf-8")
    except OSError:
        return False
    return bool(genere) and empreinte(page) == genere


def a_publier(dossier: Path, vue: str) -> bool:
    if vue == "client" and not client_publiable(dossier):
        return False
    genere = _lire(Path(dossier) / f".genere-{vue}")
    return bool(genere) and genere != _lire(Path(dossier) / f".publie-{vue}")


def marquer(dossier: Path, vue: str) -> bool:
    """Note la publication ; faux (rien noté) si la page client n'est pas publiable."""
    if vue == "client" and not client_publiable(dossier):
        return False
    genere = _lire(Path(dossier) / f".genere-{vue}")
    if genere:
        (Path(dossier) / f".publie-{vue}").write_text(genere + "\n", encoding="utf-8")
    return True


def _vue_client_active() -> bool | None:
    """Vrai ou faux selon le yaml du projet courant ; None si le yaml est invalide."""
    from tdb.config import ErreurConfig, charger_config
    res = subprocess.run(["git", "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    racine = Path(res.stdout.strip()) if res.returncode == 0 and res.stdout.strip() else Path.cwd()
    try:
        return charger_config(racine).vue_client
    except ErreurConfig:
        return None


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(prog="a-publier.sh")
    p.add_argument("--marquer", action="store_true")
    p.add_argument("vue", choices=VUES)
    p.add_argument("dossier", type=Path)
    a = p.parse_args(argv)
    if a.vue == "client":
        active = _vue_client_active()
        if active is False:
            return 0 if a.marquer else 1  # projet sans vue client : rien à publier
        if active is None:  # yaml invalide : interdits inconnus, la page client ne part pas
            print("a-publier.sh : configuration invalide, vue client non publiable", file=sys.stderr)
            return 1
    if a.marquer:
        if a.vue == "live" and not _lire(a.dossier / ".genere-live"):
            print("a-publier.sh : .genere-live absent, rien n'est marqué. "
                  "Lancer generer.py (génération complète) d'abord", file=sys.stderr)
            return 1
        if not marquer(a.dossier, a.vue):
            print("a-publier.sh : vue client bloquée, en échec ou modifiée depuis son contrôle : "
                  "rien n'est marqué", file=sys.stderr)
            return 1
        return 0
    return 0 if a_publier(a.dossier, a.vue) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
