"""Refuse a broken deck before it is built. Usage: python3 check.py <deck folder>"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import deck_model  # noqa: E402

MAX_ELEMENTS = 200
MAX_WORDS = 1200
MIN_FONT_PX = 20
MAX_DEPTH = 3
FONT_SIZE = re.compile(r"font-size\s*:\s*(\d+(?:\.\d+)?)px")
STYLE_FUNCTIONS = {"rgb", "rgba", "hsl", "hsla", "linear-gradient", "radial-gradient",
                   "repeating-linear-gradient", "repeating-radial-gradient", "calc", "min", "max", "clamp",
                   "translate", "translatex", "translatey", "rotate", "scale", "skew", "skewx", "skewy",
                   "blur", "brightness", "contrast", "grayscale", "saturate", "drop-shadow", "repeat", "minmax"}
STYLE_FUNCTION = re.compile(r"([a-z-]+)\s*\(")
SVG_REFERENCE_ATTRS = {"fill", "stroke", "clip-path", "marker-start", "marker-end", "mask", "filter"}
LOCAL_REF = re.compile(r"url\(\s*#[A-Za-z0-9_-]+\s*\)")
# The CSS parser reads escapes ("ur\l(", "\75 rl("): an SVG paint value is either a local reference
# or plain characters (no backslash, quote, slash or colon) whose only functions are colors.
PLAIN_PAINT = re.compile(r"[A-Za-z0-9#.,%()\s-]*")
PAINT_FUNCTIONS = {"rgb", "rgba", "hsl", "hsla"}
STYLE_FORBIDDEN = ("url(", "expression(", "@import", "\\", "</", "behavior:", "-moz-binding")
COLOR = re.compile(r"#[0-9A-Fa-f]{3,8}|rgba?\(\s*[\d.,%\s]+\)|hsla?\(\s*[\d.,%\sdeg]+\)")
FONT = re.compile(r"[A-Za-z0-9 ]{1,40}")
THEME_COLORS = {"fond", "texte", "titres", "accent", "accent2"}
THEME_FONTS = {"police_titres", "police_texte"}


def _paint_ok(value: str) -> bool:
    v = value.strip()
    if LOCAL_REF.fullmatch(v):
        return True
    return bool(PLAIN_PAINT.fullmatch(v)) and set(STYLE_FUNCTION.findall(v.lower())) <= PAINT_FUNCTIONS


def _theme_errors(theme) -> list[str]:
    if not isinstance(theme, dict):
        return ["deck.json: thème: doit être un objet"]
    out = []
    for key, value in theme.items():
        if key in THEME_COLORS:
            if not isinstance(value, str) or not COLOR.fullmatch(value.strip()):
                out.append(f"deck.json: thème: couleur invalide pour {key}")
        elif key in THEME_FONTS:
            if not isinstance(value, str) or not FONT.fullmatch(value):
                out.append(f"deck.json: thème: police invalide pour {key} (lettres, chiffres, espaces)")
        else:
            out.append(f"deck.json: thème: clé inconnue: {key}")
    return out


def _inside_images(folder: Path, src: str) -> bool:
    """The images folder must be a real folder of the deck, and the file must resolve inside it."""
    images = folder / "images"
    if images.is_symlink() or not images.is_dir():
        return False
    real = images.resolve()
    if not real.is_relative_to(folder.resolve()):
        return False
    return (folder / src).resolve().is_relative_to(real)


def _depth(page_id, pages):
    depth, seen = 0, set()
    while pages[page_id].parent and page_id not in seen:
        seen.add(page_id)
        page_id = pages[page_id].parent
        if page_id not in pages:
            break
        depth += 1
    return depth


def _cycles(pages):
    """Pages whose declared parent chain comes back to them."""
    found = []
    for pid, page in pages.items():
        seen, cur = {pid}, page.parent
        while cur and cur in pages:
            if cur == pid:
                found.append(pid)
                break
            if cur in seen:
                break
            seen.add(cur)
            cur = pages[cur].parent
    return found


def run(folder: Path) -> tuple[list[str], list[str]]:
    deck = deck_model.load(Path(folder))
    errors: list[str] = []
    warnings: list[str] = []
    pages = deck.pages

    for name in deck.symlinks:
        errors.append(f"{name}: lien symbolique interdit")
    for name in deck.bad_files:
        errors.append(f"pages/{name}: nom de page invalide: {Path(name).stem} (attendu [a-z0-9-], 64 au plus)")
    errors.extend(_theme_errors(deck.theme))
    if not deck.fil:
        errors.append("deck.json: fil vide")
    for pid in deck.fil:
        if pid not in pages:
            errors.append(f"deck.json: page du fil sans fichier: {pid}")
    for sec in deck.sections:
        if sec.get("debut") not in deck.fil:
            errors.append(f"deck.json: section hors du fil: {sec.get('debut')}")

    reachable = set(p for p in deck.fil if p in pages)
    todo = list(reachable)
    while todo:
        for target in pages[todo.pop()].links:
            if target in pages and target not in reachable:
                reachable.add(target)
                todo.append(target)

    cyclic = set(_cycles(pages))
    for pid in deck.fil[1:-1]:
        if pid in pages and not pages[pid].links:
            warnings.append(f"pages/{pid}.html: aucun élément cliquable sur une page du fil (rien à creuser)")
    for pid, page in pages.items():
        f = f"pages/{pid}.html"
        if page.section_id != pid:
            errors.append(f"{f}: id de section différent du fichier ({page.section_id})")
        for target in page.links:
            if target not in pages:
                errors.append(f"{f}: lien vers une page absente: {target}")
        if pid not in reachable:
            errors.append(f"{f}: page inatteignable (ni dans le fil ni liée)")
        if page.declared_parent and page.declared_parent not in pages:
            errors.append(f"{f}: parent inconnu: {page.declared_parent}")
        if pid in cyclic:
            errors.append(f"{f}: cycle de parents")
        if page.elements > MAX_ELEMENTS:
            errors.append(f"{f}: trop d'éléments: {page.elements} (200 au plus)")
        if page.words > MAX_WORDS:
            errors.append(f"{f}: trop de mots: {page.words} (1200 au plus)")
        for style in page.styles:
            for size in FONT_SIZE.findall(style):
                if float(size) < MIN_FONT_PX:
                    errors.append(f"{f}: texte sous 20 px: {size}px")
        if chr(0x2014) in page.text:
            errors.append(f"{f}: tiret cadratin dans le texte")
        if chr(0x2013) in page.text:
            errors.append(f"{f}: tiret demi-cadratin dans le texte")
        if page.has_script:
            errors.append(f"{f}: script interdit")
        for tag in sorted(set(page.tags) - deck_model.ALLOWED_TAGS - {"script"}):
            errors.append(f"{f}: balise interdite: {tag}")
        for attr in sorted(set(page.attributes)):
            if not deck_model._attr_allowed(attr):
                errors.append(f"{f}: attribut interdit: {attr}")
        if page.declarations:
            errors.append(f"{f}: déclaration interdite (<!...> ou <?...>)")
        for name in sorted(set(page.duplicates)):
            errors.append(f"{f}: attribut en double: {name}")
        for style in page.styles:
            low = style.lower()
            for bad in STYLE_FORBIDDEN:
                if bad in low:
                    errors.append(f"{f}: style interdit: {bad}")
            for fn in sorted(set(STYLE_FUNCTION.findall(low)) - STYLE_FUNCTIONS):
                errors.append(f"{f}: style interdit: {fn}(")
        for tag, name, value in page.tag_attrs:
            if name in SVG_REFERENCE_ATTRS and not _paint_ok(value):
                errors.append(f"{f}: référence externe interdite: {name}")
            if (name == "href" or name.endswith(":href")) and tag != "a" and not value.strip().startswith("#"):
                errors.append(f"{f}: lien hors de <a> interdit: {tag}")
        for href in page.hrefs:
            h = "".join(href.split()).lower()
            if h.startswith("javascript:"):
                errors.append(f"{f}: URL javascript interdite")
            elif not (h.startswith("#") or h.startswith("https://") or h.startswith("mailto:")):
                errors.append(f"{f}: lien interdit: {href} (seuls #page, https:// et mailto: sont permis)")
        for src in page.images:
            if not src.startswith("images/") or not _inside_images(deck.folder, src):
                errors.append(f"{f}: image hors de images/: {src}")
            elif not (deck.folder / src).is_file():
                errors.append(f"{f}: image absente: {src}")

        if pid not in deck.fil and page.parent and page.parent in pages and pid not in cyclic:
            depth = _depth(pid, pages)
            if depth > MAX_DEPTH:
                warnings.append(f"{f}: page de détail à profondeur {depth} du fil (3 conseillé)")
    return errors, warnings


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: check.py <deck folder>", file=sys.stderr)
        return 2
    errors, warnings = run(Path(argv[1]))
    for w in warnings:
        print(f"conseil: {w}")
    for e in errors:
        print(f"erreur: {e}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
