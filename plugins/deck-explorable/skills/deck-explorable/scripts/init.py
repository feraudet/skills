"""Create a new deck folder. Usage: python3 init.py <folder> "<titre>" """
from __future__ import annotations

import html
import json
import sys
from pathlib import Path

THEME = {"fond": "#F5F7FA", "texte": "#3D4F61", "titres": "#1B2A4A", "accent": "#2F80ED", "accent2": "#27C3A8",
         "police_titres": "Space Grotesk", "police_texte": "IBM Plex Sans"}


def init(folder: Path, titre: str) -> None:
    folder = Path(folder)
    if (folder / "deck.json").exists():
        raise FileExistsError(f"{folder / 'deck.json'} existe déjà")
    (folder / "pages").mkdir(parents=True, exist_ok=True)
    (folder / "images").mkdir(exist_ok=True)
    meta = {"titre": titre, "theme": THEME, "fil": ["cover"],
            "sections": [{"titre": "Introduction", "debut": "cover"}], "artifact": None}
    (folder / "deck.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (folder / "pages" / "cover.html").write_text(
        "<!-- titre: Couverture -->\n"
        '<section class="page" id="cover" style="justify-content:center">\n'
        f"<h1>{html.escape(titre)}</h1>\n"
        '<p class="note">← → pour dérouler, clic sur un bloc pour le détail, P pour le plan.</p>\n'
        "</section>\n", encoding="utf-8")
    (folder / ".gitignore").write_text("dist/\n", encoding="utf-8")


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print('usage: init.py <folder> "<titre>"', file=sys.stderr)
        return 2
    try:
        init(Path(argv[1]), argv[2])
    except FileExistsError as e:
        print(f"erreur: {e}", file=sys.stderr)
        return 1
    print(argv[1])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
