#!/usr/bin/env python3
"""Construit l'atelier HTML d'un deck a partir de notes.json.

    build.py <dir-deck>            lit <dir>/notes.json, ecrit <dir>/atelier.html et <dir>/prez.html
    build.py <dir-deck> --init     cree un notes.json squelette depuis slides/*.png

Un deck est un repertoire :

    prompts/   _charte.txt + NN-slug.txt        entree de deck.sh (skill infographie)
    slides/    NN-slug.png + NN-slug-full.txt   sortie de deck.sh
    notes.json                                  titres, texte de l'image, notes d'orateur
    atelier.html                                genere ici, pour travailler (notes, prompts, variantes)
    prez.html                                   genere ici, pour projeter : les images seules

L'atelier n'a aucune dependance reseau hors Google Fonts : les prompts sont inlines dans
la page, parce que fetch() est refuse sur file://. Les images restent des chemins
relatifs, ce qui evite un HTML de 10 Mo.
"""
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / "templates" / "atelier.html"
PREZ_TEMPLATE = Path(__file__).resolve().parent.parent / "templates" / "prez.html"


def die(msg):
    print(f"build.py: {msg}", file=sys.stderr)
    sys.exit(1)


def init(deck: Path):
    notes = deck / "notes.json"
    if notes.exists():
        die(f"{notes} existe deja, je ne l'ecrase pas")
    pngs = sorted(p for p in (deck / "slides").glob("*.png") if not re.search(r"-v\d", p.stem))
    if not pngs:
        die(f"aucun PNG dans {deck / 'slides'} : lancer deck.sh d'abord")
    slides = []
    for p in pngs:
        m = re.match(r"(\d+)-(.+)", p.stem)
        sid, slug = (m.group(1), m.group(2)) if m else (p.stem, p.stem)
        full = deck / "slides" / f"{p.stem}-full.txt"
        alt = deck / "slides" / f"{p.stem}.prompt.txt"
        prompt = full if full.exists() else (alt if alt.exists() else None)
        slides.append({
            "id": sid,
            "eyebrow": f"Slide {sid} · {slug}",
            "title": slug.replace("-", " ").capitalize(),
            "file": f"slides/{p.name}",
            "prompt": f"slides/{prompt.name}" if prompt else "",
            "said": [["titre", ""]],
            "notes": ["…"],
            "retouches": "",
        })
    data = {"title": deck.name, "subtitle": f"{len(slides)} slides", "slug": deck.name, "slides": slides}
    notes.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{notes} : {len(slides)} slides, a completer (titres, said, notes)")


def build(deck: Path):
    notes = deck / "notes.json"
    if not notes.exists():
        die(f"{notes} absent : build.py {deck} --init pour le creer")
    data = json.loads(notes.read_text(encoding="utf-8"))
    for s in data.get("slides", []):
        for k in ("id", "title", "file", "notes"):
            if k not in s:
                die(f"slide sans champ '{k}' : {json.dumps(s, ensure_ascii=False)[:80]}")
        if not (deck / s["file"]).exists():
            die(f"image absente : {s['file']}")
        s.setdefault("eyebrow", f"Slide {s['id']}")
        s.setdefault("said", [])
        s.setdefault("retouches", "")
        s["promptFile"] = s.get("prompt", "")
        p = deck / s["promptFile"] if s["promptFile"] else None
        s["prompt"] = p.read_text(encoding="utf-8") if p and p.exists() else ""
        for a in s.get("alternatives", []):
            if not (deck / a["file"]).exists():
                die(f"alternative absente : {a['file']}")
    data.setdefault("slug", deck.name)
    data["builtAt"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    # </script> dans une note fermerait le bloc : on le neutralise dans le JSON inline.
    payload = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    html = TEMPLATE.read_text(encoding="utf-8")
    html = html.replace("__TITLE__", data.get("title", deck.name)).replace("__DECK_JSON__", payload)
    out = deck / "atelier.html"
    out.write_text(html, encoding="utf-8")
    print(f"{out} : {len(data['slides'])} slides")
    # prez.html : les images seules, plein ecran, pour projeter. L'atelier reste pour travailler.
    files = [s["file"] for s in data["slides"]]
    prez = PREZ_TEMPLATE.read_text(encoding="utf-8")
    prez = prez.replace("__TITLE__", data.get("title", deck.name)).replace("__FILES_JSON__", json.dumps(files))
    (deck / "prez.html").write_text(prez, encoding="utf-8")
    print(f"{deck / 'prez.html'} : projection, F plein ecran, fleches, N masque le compteur")
    print(f"open '{out}'")


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__, file=sys.stderr)
        sys.exit(2)
    deck = Path(args[0]).expanduser().resolve()
    if not deck.is_dir():
        die(f"{deck} n'est pas un repertoire")
    if "--init" in args:
        init(deck)
    else:
        build(deck)


if __name__ == "__main__":
    main()
