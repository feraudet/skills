#!/usr/bin/env python3
"""Assemble un deck artefact : remplace les {{...}} d'un .src.html par des data URI.

  {{icone:aws/arch-aws-lambda}}   une icone de engine/assets/icones/ (svg ou png)
  {{prop:origami-cle}}            un composant de engine/assets/props/
  {{fichier:/chemin/photo.webp}}  n'importe quel fichier

Usage :
  deck-artefact.py deck.src.html deck.html            # le fichier a publier
  deck-artefact.py deck.src.html local.html --local   # + <meta charset>, pour Playwright

Un {{...}} non resolu fait echouer le script : jamais d'image vide en silence.
"""
import base64, mimetypes, re, sys
from pathlib import Path

ICI = Path(__file__).resolve().parent.parent / "engine" / "assets"
MOTIF = re.compile(r"\{\{(icone|prop|fichier):([^}]+)\}\}")


def trouver(genre, nom):
    if genre == "fichier":
        return Path(nom).expanduser()
    base = ICI / ("icones" if genre == "icone" else "props")
    for ext in ("", ".svg", ".png", ".webp", ".jpg"):
        p = base / (nom + ext)
        if p.is_file():
            return p
    return base / nom


def data_uri(p):
    mime = mimetypes.guess_type(p.name)[0] or "application/octet-stream"
    if p.suffix == ".svg":
        mime = "image/svg+xml"
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 2:
        sys.exit(__doc__)
    src, out = map(Path, args)
    html = src.read_text(encoding="utf-8")
    manquants, cache = [], {}

    def remplacer(m):
        p = trouver(m.group(1), m.group(2).strip())
        # un en-tete AppleDouble (00 05 16 07) porte un nom .svg mais pas d'image
        if not p.is_file() or p.read_bytes()[:4] == b"\x00\x05\x16\x07":
            manquants.append(m.group(0))
            return m.group(0)
        if p not in cache:
            cache[p] = data_uri(p)
        return cache[p]

    html = MOTIF.sub(remplacer, html)
    if manquants:
        sys.exit("introuvables : " + ", ".join(sorted(set(manquants))))
    if "--local" in sys.argv:
        html = '<!doctype html><meta charset="utf-8">\n' + html
    out.write_text(html, encoding="utf-8")
    print(f"{out} : {len(html) // 1024} Ko, {len(cache)} images embarquees", file=sys.stderr)


if __name__ == "__main__":
    main()
