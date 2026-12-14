#!/usr/bin/env python3
"""Détoure une planche MAI à fond magenta, la découpe et nettoie chaque composant.

MAI ignore --background transparent : on lui demande un fond uni #FF00FF, qu'il rend en magenta
plus ou moins foncé (srgb(151,25,91) mesuré le 2026-10-01), avec une ombre plus sombre sous
chaque objet. Le premier détourage, en tout ou rien sur la planche brute (275 px par case), a
été jugé « très grossier » (2026-10-06) : bords en escalier, liseré lie-de-vin sous les objets.
Ce script :
  1. agrandit la planche x4 avec Real-ESRGAN (Upscayl) si --agrandir, avant tout calcul ;
  2. calcule pour chaque pixel une teinte magenta, ((R+B)/2 - G) / max(R,B) : ~0,6 sur le fond
     ET dans son ombre portée, moins de 0,2 sur les pastels, y compris l'ombre rosée du pêche ;
  3. ne traite comme fond que ce qui est relié au bord de l'image (remplissage ImageMagick) : une
     ombre pêche enfermée dans un objet reste opaque ;
  4. donne un alpha DOUX dans la bande de transition (pas d'escalier), puis décontamine la couleur
     (on retire la part de magenta mélangée au bord) ;
  5. découpe en grille, garde la plus grande forme de chaque case (les fragments venus des cases
     voisines touchent le bord du recadrage), recadre sur l'alpha.

usage: detourer-planche.py planche.png --colonnes 5 --lignes 4 --out engine/assets/props \\
       --prefixe argile- --noms "a,b,c,..." [--agrandir] [--garder nom1,nom2] [--max 600]
"""
import argparse
import subprocess
import tempfile
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

UPSCAYL = Path("/Applications/Upscayl.app/Contents/Resources")
HAUT, BAS = 0.42, 0.20          # teinte magenta normalisée : >= HAUT transparent, <= BAS opaque


def agrandir(src, dst):
    subprocess.run([str(UPSCAYL / "bin/upscayl-bin"), "-i", str(src), "-o", str(dst), "-m", str(UPSCAYL / "models"),
                    "-n", "high-fidelity-4x", "-s", "4", "-f", "png"], check=True, capture_output=True)


def relie_au_bord(masque):
    """Pixels du masque connectés au bord de l'image, par remplissage ImageMagick (rapide en C)."""
    with tempfile.TemporaryDirectory() as d:
        src, dst = Path(d) / "m.png", Path(d) / "r.png"
        Image.fromarray((masque * 255).astype(np.uint8)).convert("RGB").save(src)
        h, w = masque.shape
        draws = []
        for (x, y) in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 0), (w // 2, h - 1), (0, h // 2), (w - 1, h // 2)]:
            if masque[y, x]:
                draws += ["-draw", f"color {x},{y} floodfill"]
        subprocess.run(["magick", str(src), "-fill", "#FF0000", "-fuzz", "1%", *draws, str(dst)], check=True)
        r = np.array(Image.open(dst).convert("RGB")).astype(int)
    return (r[..., 0] > 200) & (r[..., 1] < 60)


def composantes(m):
    h, w = m.shape
    lab = np.zeros((h, w), int)
    tailles, n = [], 0
    for y in range(h):
        for x in range(w):
            if m[y, x] and not lab[y, x]:
                n += 1
                q, c = deque([(y, x)]), 0
                lab[y, x] = n
                while q:
                    cy, cx = q.popleft()
                    c += 1
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            yy, xx = cy + dy, cx + dx
                            if 0 <= yy < h and 0 <= xx < w and m[yy, xx] and not lab[yy, xx]:
                                lab[yy, xx] = n
                                q.append((yy, xx))
                tailles.append(c)
    return lab, tailles


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("planche")
    ap.add_argument("--colonnes", type=int, required=True)
    ap.add_argument("--lignes", type=int, required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--noms", required=True)
    ap.add_argument("--prefixe", default="")
    ap.add_argument("--garder", default="")
    ap.add_argument("--agrandir", action="store_true")
    ap.add_argument("--max", type=int, default=600, help="côté max d'un composant en sortie")
    a = ap.parse_args()
    noms, garder = a.noms.split(","), set(filter(None, a.garder.split(",")))
    src = Path(a.planche)
    if a.agrandir:
        x4 = src.with_name(src.stem.replace("-brut", "") + "-x4.png")
        if not x4.exists():
            agrandir(src, x4)
        src = x4
    im = np.array(Image.open(src).convert("RGB")).astype(float)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    # teinte magenta, normalisée par la luminosité : l'ombre portée (magenta plus sombre) a le
    # même score que le fond, alors qu'un score brut la laissait en liseré lie-de-vin (2026-10-06)
    score = ((r + b) / 2 - g) / np.maximum(np.maximum(r, b), 1)
    coins = np.concatenate([im[:20, :20].reshape(-1, 3), im[:20, -20:].reshape(-1, 3),
                            im[-20:, :20].reshape(-1, 3), im[-20:, -20:].reshape(-1, 3)])
    fond = np.median(coins, axis=0)
    print(f"fond mesuré : srgb({fond[0]:.0f},{fond[1]:.0f},{fond[2]:.0f})")
    zone = relie_au_bord(score > BAS)
    alpha = np.ones_like(score)
    alpha[zone] = np.clip((HAUT - score[zone]) / (HAUT - BAS), 0, 1)
    # poches de fond enfermées dans un objet (trou d'une clé, intérieur d'un sablier) : seulement si
    # franchement magenta, pour ne pas toucher l'ombre rosée des objets pêche (~0,17)
    alpha = np.minimum(alpha, np.clip((0.55 - score) / 0.12, 0, 1))
    a3 = np.maximum(alpha, 0.05)[..., None]
    rgb = np.clip((im - (1 - a3) * fond) / a3, 0, 255)
    H, W = alpha.shape
    ch, cw = H / a.lignes, W / a.colonnes
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for k, nom in enumerate(noms):
        i, j = divmod(k, a.colonnes)
        y0, y1, x0, x1 = int(i * ch), int((i + 1) * ch), int(j * cw), int((j + 1) * cw)
        al, cl = alpha[y0:y1, x0:x1].copy(), rgb[y0:y1, x0:x1]
        if nom not in garder:
            pas = max(1, int(round(cw / 275)))           # composantes calculées en basse résolution
            petit = al[::pas, ::pas] > 0.5
            lab, t = composantes(petit)
            if t:
                gr = int(np.argmax(t)) + 1
                ok = [gr]
                h, w = petit.shape
                for n, c in enumerate(t, 1):
                    if n == gr or c < 0.04 * max(t):
                        continue
                    ys, xs = np.where(lab == n)
                    if not (ys.min() == 0 or xs.min() == 0 or ys.max() == h - 1 or xs.max() == w - 1):
                        ok.append(n)
                garde = np.isin(lab, ok)
                garde = np.repeat(np.repeat(garde, pas, axis=0), pas, axis=1)[:al.shape[0], :al.shape[1]]
                # une marge autour de la forme gardée, pour ne pas rogner le bord doux
                gm = Image.fromarray((garde * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * pas + 1))
                al = al * (np.array(gm) > 0)
        pil = Image.fromarray(np.dstack([cl, al * 255]).astype(np.uint8), "RGBA")
        bb = Image.fromarray(((al > 0.02) * 255).astype(np.uint8)).getbbox()
        if bb:
            pil = pil.crop(bb)
        if max(pil.size) > a.max:
            f = a.max / max(pil.size)
            pil = pil.resize((round(pil.size[0] * f), round(pil.size[1] * f)), Image.LANCZOS)
        pil.save(out / f"{a.prefixe}{nom}.png")
        print(f"  {a.prefixe}{nom}: {pil.size[0]}x{pil.size[1]}")


if __name__ == "__main__":
    main()
