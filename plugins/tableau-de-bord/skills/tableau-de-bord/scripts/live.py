#!/usr/bin/env python3
"""Écrit sur stdout le lot ArtifactData de la vue live : `live.py lot [racine]`."""
import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from tdb.config import ErreurConfig, charger_config  # noqa: E402
from tdb.live import lot_live  # noqa: E402


def lire_versions(chemin: str) -> dict[str, int]:
    """Le fichier `--versions` : {"collection/doc_id": version entière}. Lève ValueError sinon."""
    try:
        versions = json.loads(Path(chemin).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        raise ValueError(f"fichier versions illisible ({e})") from e
    if not isinstance(versions, dict) or not all(
            isinstance(k, str) and isinstance(v, int) and not isinstance(v, bool)
            for k, v in versions.items()):
        raise ValueError("fichier versions : un dictionnaire {\"collection/doc_id\": version entière} est attendu")
    return versions


def main(argv: list[str]) -> int:
    if not argv or argv[0] != "lot":
        print("usage : live.py lot [--versions fichier.json] [racine]", file=sys.stderr)
        return 2
    reste = argv[1:]
    versions = None
    if "--versions" in reste:
        i = reste.index("--versions")
        if i + 1 >= len(reste):
            print("usage : live.py lot [--versions fichier.json] [racine]", file=sys.stderr)
            return 2
        try:
            versions = lire_versions(reste[i + 1])
        except ValueError as e:
            print(f"Options invalides, versions : {e}", file=sys.stderr)
            return 1
        del reste[i:i + 2]
    racine = Path(reste[0]) if reste else Path.cwd()
    try:
        live = charger_config(racine).live
    except ErreurConfig as e:
        print(f"Configuration invalide, champ « {e.champ} » : {e.message}", file=sys.stderr)
        return 1
    if live is None:
        print("Configuration invalide, champ « live » : bloc absent", file=sys.stderr)
        return 1
    try:
        lot = lot_live(live, datetime.now().strftime("%Y-%m-%d %H:%M"), versions)
    except ValueError as e:
        print(f"Lot impossible : {e}", file=sys.stderr)
        return 1
    print(json.dumps(lot, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
