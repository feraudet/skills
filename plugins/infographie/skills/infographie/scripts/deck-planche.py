#!/usr/bin/env python3
"""Planche contact des captures d'un deck : planche.py <nom> <largeur> -> $SHOTS/<nom>-<largeur>-planche.png"""
import glob, os, sys
from PIL import Image

base = os.environ.get("SHOTS", ".playwright-mcp/shots")  # dossier des captures de deck-captures.js
nom, w = sys.argv[1], sys.argv[2]
fs = sorted(glob.glob(f"{base}/{nom}-{w}-[0-9][0-9].png"))
cols = 2 if w == "1300" else 5
cell = 900 if w == "1300" else 300
ims = []
for f in fs:
    im = Image.open(f).convert("RGB")
    r = cell / im.width
    ims.append(im.resize((cell, int(im.height * r))))
rows = [ims[i:i + cols] for i in range(0, len(ims), cols)]
H = sum(max(i.height for i in row) + 10 for row in rows)
sheet = Image.new("RGB", (cols * (cell + 10), H), "white")
y = 0
for row in rows:
    x = 0
    for im in row:
        sheet.paste(im, (x, y))
        x += cell + 10
    y += max(i.height for i in row) + 10
out = f"{base}/{nom}-{w}-planche.png"
sheet.save(out)
print(out, sheet.size)
