"""Détoure une case de planche : fond = pixels proches de la couleur du coin ET reliés au bord.

usage: key.py planche.png col lig colonnes lignes out.png
"""
import sys
from collections import deque

import numpy as np
from PIL import Image

src, col, lig, ncol, nlig, out = sys.argv[1], *map(int, sys.argv[2:6]), sys.argv[6]
im = Image.open(src).convert("RGB")
W, H = im.size
cw, ch = W // ncol, H // nlig
cell = np.asarray(im.crop((col * cw, lig * ch, (col + 1) * cw, (lig + 1) * ch))).astype(int)
h, w, _ = cell.shape
bg = np.median(np.concatenate([cell[:4, :4].reshape(-1, 3), cell[-4:, -4:].reshape(-1, 3)]), axis=0)
dist = np.sqrt(((cell - bg) ** 2).sum(axis=2))
near = dist < 60
seen = np.zeros((h, w), bool)
q = deque((y, x) for y in range(h) for x in (0, w - 1)) + deque((y, x) for x in range(w) for y in (0, h - 1))
while q:
    y, x = q.popleft()
    if seen[y, x] or not near[y, x]:
        continue
    seen[y, x] = True
    for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        ny, nx = y + dy, x + dx
        if 0 <= ny < h and 0 <= nx < w and not seen[ny, nx]:
            q.append((ny, nx))
alpha = np.where(seen, 0, 255).astype(np.uint8)
# soft edge: background pixels touching the object get a partial alpha from their distance
edge = seen & (dist >= 30)
alpha[edge] = np.clip((dist[edge] - 30) / 30 * 255, 0, 255).astype(np.uint8)
rgba = np.dstack([cell.astype(np.uint8), alpha])
img = Image.fromarray(rgba, "RGBA")
img = img.crop(img.getbbox())
img.save(out)
print(img.size)
