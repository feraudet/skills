"""Convert a deck of the Slides artifact type into an explorable deck.
Usage: python3 from_slides.py <slides root> <deck folder> [--blobs <folder of <id>.<ext> files>]
<slides root> holds project/deck.json and project/slides/<id>.html, as read with the Artifact tool."""
from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import sys
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import deck_model  # noqa: E402
import init as init_mod  # noqa: E402

BLOB_ID = re.compile(r"[0-9A-Za-z]{1,64}")
DROPPED_WITH_CONTENT = {"aside", "x-embed"}
DROPPED_ALONE = {"x-icon", "x-connector"}


class _Converter(HTMLParser):
    def __init__(self, slide_id: str, blobs: dict[str, Path], images_dir: Path):
        super().__init__(convert_charrefs=True)
        self.slide_id = slide_id
        self.blobs = blobs
        self.images_dir = images_dir
        self.out: list[str] = []
        self.warnings: list[str] = []
        self._skip = 0

    def _attrs(self, attrs) -> str:
        parts = []
        for name, value in attrs:
            if deck_model._attr_allowed(name) and name != "class":
                parts.append(name if value is None else f'{name}="{html.escape(value, quote=True)}"')
        return (" " + " ".join(parts)) if parts else ""

    def _image(self, attrs) -> None:
        a = dict(attrs)
        src = a.get("src") or ""
        if src.startswith("/_blob/"):
            blob_id = src[len("/_blob/"):]
            if not BLOB_ID.fullmatch(blob_id):
                self.warnings.append(f"{self.slide_id}: id d'image invalide: {blob_id!r} (image retirée)")
                return
            path = self.blobs.get(blob_id)
            if not path or not Path(path).is_file():
                self.warnings.append(f"{self.slide_id}: image absente: {blob_id} (remplacée par son texte)")
                self.out.append(f'<p class="note">Image absente : {html.escape(a.get("alt") or blob_id)}</p>')
                return
            name = f"{blob_id}{Path(path).suffix.lower() or '.png'}"
            shutil.copyfile(path, self.images_dir / name)
            attrs = [(k, f"images/{name}" if k == "src" else v) for k, v in attrs]
        self.out.append(f"<img{self._attrs(attrs)}>")

    def handle_starttag(self, tag, attrs):
        if self._skip:
            if tag in DROPPED_WITH_CONTENT:
                self._skip += 1
            return
        if tag in DROPPED_WITH_CONTENT:
            self._skip = 1
            return
        if tag in DROPPED_ALONE:
            self.warnings.append(f"{self.slide_id}: {tag} retiré ({dict(attrs).get('name', '')})")
            return
        if tag == "img":
            self._image(attrs)
            return
        if tag == "x-shape":
            self.out.append(f"<div{self._attrs(attrs)}></div>")
            return
        if tag not in deck_model.ALLOWED_TAGS:
            self.warnings.append(f"{self.slide_id}: balise {tag} retirée")
            return
        extra = ' class="page"' if tag == "section" else ""
        self.out.append(f"<{tag}{extra}{self._attrs(attrs)}>")

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        if self._skip:
            if tag in DROPPED_WITH_CONTENT:
                self._skip -= 1
            return
        if tag in DROPPED_ALONE or tag in ("x-shape", "img") or tag not in deck_model.ALLOWED_TAGS:
            return
        if tag not in deck_model.VOID_TAGS:
            self.out.append(f"</{tag}>")

    def handle_data(self, data):
        if not self._skip:
            self.out.append(html.escape(data, quote=False))


KICKER = re.compile(r"<p\b[^>]*>([^<]{1,60})</p>\s*(?:</div>\s*)?<h[12]\b")


def _title_header(body: str) -> str:
    """A slide's kicker (the short line above its heading) makes a better breadcrumb title than the heading."""
    m = KICKER.search(body)
    if not m:
        return ""
    title = " ".join(html.unescape(m.group(1)).split()).replace("|", "/").replace("--", "-")
    return f"<!-- titre: {title} -->\n" if title else ""


def convert(slides_root: Path, out: Path, blobs: dict[str, Path]) -> list[str]:
    slides_root, out = Path(slides_root), Path(out)
    meta = json.loads((slides_root / "project" / "deck.json").read_text(encoding="utf-8"))
    warnings: list[str] = []
    order = []
    for s in meta.get("order", []):
        if not isinstance(s, str) or not deck_model.PAGE_ID.fullmatch(s):
            warnings.append(f"id de diapo invalide: {s!r} (diapo ignorée)")
        elif (slides_root / "project" / "slides" / f"{s}.html").is_file():
            order.append(s)
    init_mod.init(out, meta.get("title") or "Deck")
    (out / "pages" / "cover.html").unlink()
    for slide_id in order:
        conv = _Converter(slide_id, blobs, out / "images")
        conv.feed((slides_root / "project" / "slides" / f"{slide_id}.html").read_text(encoding="utf-8"))
        conv.close()
        body = "".join(conv.out).strip()
        (out / "pages" / f"{slide_id}.html").write_text(_title_header(body) + body + "\n", encoding="utf-8")
        warnings.extend(conv.warnings)
    starts = sorted(((order.index(s["start"]), s.get("description") or key, s["start"])
                     for key, s in (meta.get("sections") or {}).items() if s.get("start") in order))
    deck = json.loads((out / "deck.json").read_text(encoding="utf-8"))
    deck["fil"] = order
    deck["sections"] = [{"titre": titre, "debut": start} for _, titre, start in starts]
    (out / "deck.json").write_text(json.dumps(deck, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return warnings


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("slides_root")
    parser.add_argument("deck")
    parser.add_argument("--blobs", help="dossier des images <id>.<ext> téléchargées")
    args = parser.parse_args(argv[1:])
    blobs = {p.stem: p for p in Path(args.blobs).iterdir() if p.is_file()} if args.blobs else {}
    try:
        warnings = convert(Path(args.slides_root), Path(args.deck), blobs)
    except FileExistsError as e:
        print(f"erreur: {e}", file=sys.stderr)
        return 1
    for w in warnings:
        print(f"conseil: {w}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
