"""Assemble a deck folder into one self-contained HTML file: <deck>/dist/deck.html.
Usage: python3 build.py <deck folder>"""
from __future__ import annotations

import base64
import html
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check  # noqa: E402
import deck_model  # noqa: E402

RUNTIME = Path(__file__).resolve().parent.parent / "runtime"
MAX_BYTES = 15 * 1024 * 1024
MIME = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".gif": "image/gif",
        ".webp": "image/webp", ".svg": "image/svg+xml"}
FONT_NAME = re.compile(r"[A-Za-z0-9 ]{1,40}")

LIGHT = {"fond": "#F5F7FA", "texte": "#3D4F61", "titres": "#1B2A4A", "accent": "#2F80ED", "accent2": "#27C3A8"}
DARK = {"fond": "#161B22", "texte": "#C9D3DE", "titres": "#F0F4F8", "carte": "#1F2630", "trait": "#2E3846",
        "fond-ecran": "#0D1117", "texte-doux": "#8B98A8"}


class BuildError(Exception):
    pass


def _theme_css(theme: dict) -> str:
    t = {**LIGHT, **{k: v for k, v in theme.items() if not k.startswith("police")}}
    light = {
        "fond": t["fond"], "texte": t["texte"], "titres": t["titres"], "accent": t["accent"], "accent2": t["accent2"],
        "carte": "#FFFFFF", "trait": "#DDE3EA", "fond-ecran": "#E9EDF2", "texte-doux": "#6B7A90",
        "vert": "#1E8C78", "orange": "#FF9F43", "rouge": "#C0392B", "gris": "#7F8C9B",
    }
    fonts = {
        "police-titres": f"'{theme.get('police_titres', 'system-ui')}'",
        "police-texte": f"'{theme.get('police_texte', 'system-ui')}'",
    }

    def block(values: dict) -> str:
        return "".join(f"--{k}:{v};" for k, v in values.items())

    dark = {**DARK, "accent": t["accent"], "accent2": t["accent2"]}
    # The dark theme only reaches the chrome around the canvas: a page is a designed slide, often with
    # inline light backgrounds and dark text, so its own variables always stay light.
    page = {k: light[k] for k in ("fond", "texte", "titres", "carte", "trait", "texte-doux")}
    return (f":root{{{block(light)}{block(fonts)}}}\n"
            f"@media (prefers-color-scheme: dark){{:root:not([data-theme=\"light\"]){{{block(dark)}}}}}\n"
            f":root[data-theme=\"dark\"]{{{block(dark)}}}\n"
            f".page{{{block(page)}}}\n")


def _fonts_link(theme: dict) -> str:
    families = []
    for key in ("police_titres", "police_texte"):
        name = theme.get(key)
        if name and FONT_NAME.fullmatch(name) and name not in families:
            families.append(name)
    if not families:
        return ""
    query = "&".join(f"family={name.replace(' ', '+')}:wght@400;600;700" for name in families)
    return f'<link rel="stylesheet" href="https://fonts.googleapis.com/css2?{query}&display=swap">'


def _inline_images(page: deck_model.Page, folder: Path) -> str:
    """Inline exactly the image paths the check validated (parsed by the same HTML reader)."""
    out = page.safe_html
    for src in sorted(set(s for s in page.images if s.startswith("images/")), key=len, reverse=True):
        f = folder / src
        mime = MIME.get(f.suffix.lower(), "application/octet-stream")
        data = base64.b64encode(f.read_bytes()).decode("ascii")
        pattern = re.compile(r"(\bsrc\s*=\s*)([\"'])" + re.escape(html.escape(src, quote=True)) + r"\2", re.I)
        out = pattern.sub(lambda m: f'{m.group(1)}"data:{mime};base64,{data}"', out)
    return out


def _ordered_ids(deck: deck_model.Deck) -> list[str]:
    return [p for p in deck.fil if p in deck.pages] + sorted(p for p in deck.pages if p not in deck.fil)


def build(folder: Path) -> Path:
    folder = Path(folder)
    errors, _ = check.run(folder)
    if errors:
        raise BuildError("contrôle en échec:\n" + "\n".join(errors))
    deck = deck_model.load(folder)
    ids = _ordered_ids(deck)

    templates = []
    for pid in ids:
        body = _inline_images(deck.pages[pid], folder).strip()
        templates.append(f'<template data-page="{pid}">\n{body}\n</template>')

    data = {
        "titre": deck.titre,
        "fil": deck.fil,
        "sections": [{"titre": s.get("titre", ""), "debut": s.get("debut")} for s in deck.sections],
        "pages": {pid: {"titre": deck.pages[pid].titre, "parent": deck.pages[pid].parent,
                        "liens": sorted({l for l in deck.pages[pid].links if l in deck.pages and l != pid})}
                  for pid in ids},
    }
    # No "<" at all: "</script>" would close the block, "<!--<script>" would swallow deck.js.
    data_json = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")

    shell = (RUNTIME / "deck.html").read_text(encoding="utf-8")
    parts = {
        "<!--DECK_TITLE-->": html.escape(deck.titre),
        "<!--DECK_FONTS-->": _fonts_link(deck.theme),
        "/*DECK_THEME*/": _theme_css(deck.theme),
        "/*DECK_CSS*/": (RUNTIME / "deck.css").read_text(encoding="utf-8"),
        "/*DECK_JS*/": (RUNTIME / "deck.js").read_text(encoding="utf-8"),
        "<!--DECK_PAGES-->": "\n".join(templates),
        "<!--DECK_DATA-->": f'<script id="deck-data" type="application/json">{data_json}</script>',
    }
    out = shell
    for marker, value in parts.items():
        out = out.replace(marker, value, 1)

    size = len(out.encode("utf-8"))
    if size > MAX_BYTES:
        raise BuildError(f"deck assemblé trop gros: {size // (1024 * 1024)} Mo (15 Mo au plus)")
    dist = folder / "dist"
    target = dist / "deck.html"
    if dist.is_symlink() or target.is_symlink():
        raise BuildError("dist/ ou dist/deck.html est un lien symbolique : refusé")
    dist.mkdir(exist_ok=True)
    tmp = dist / ".deck.html.tmp"
    if tmp.is_symlink():
        tmp.unlink()
    tmp.write_text(out, encoding="utf-8")
    os.replace(tmp, target)
    return target


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: build.py <deck folder>", file=sys.stderr)
        return 2
    try:
        print(build(Path(argv[1])))
    except BuildError as e:
        print(f"erreur: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
