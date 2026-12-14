"""Détoure une planche sur fond uni en démélangeant les pixels de bord.

Pour chaque pixel P, sur un fond magenta de couleur connue B : alpha vient de la clé
min(R, B) - G, qui vaut K sur le fond et 0 ou moins pour toutes les couleurs de la palette
(gris, blanc, bleu, ambre, vert), et varie linéairement sur un bord mélangé. Puis la couleur
du trait est recalculée par F = B + (P - B) / alpha. Sans ce calcul, un pixel de bord moitié
trait moitié magenta garde une teinte verte une fois le magenta retiré.

usage : detour_propre.py planche.png colonnes lignes dossier nom1,nom2,... [taille_max]
"""
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

src, cols, rows, out, noms = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), Path(sys.argv[4]), sys.argv[5].split(",")
taille = int(sys.argv[6]) if len(sys.argv) > 6 else 400
img = np.asarray(Image.open(src).convert("RGB")).astype(np.float64)
h, w, _ = img.shape
bord = np.concatenate([img[:8].reshape(-1, 3), img[-8:].reshape(-1, 3), img[:, :8].reshape(-1, 3), img[:, -8:].reshape(-1, 3)])
fond = np.median(bord, axis=0)

def cle(px):
    return np.minimum(px[..., 0], px[..., 2]) - px[..., 1]

K = float(cle(fond))
MARGE = 6.0   # bruit du fond, mesuré à ±2 sur chaque canal
alpha = 1 - np.clip((cle(img) - 0) / (K - MARGE), 0, 1)
diff = img - fond
a = np.maximum(alpha, 1e-3)[..., None]
couleur = np.clip(fond + diff / a, 0, 255)
# Sur le bord, un pixel mélange le trait sombre et le magenta, avec en plus un léger bruit vert
# que MAI laisse dans le flou. On le projette sur la droite fond -> trait : la projection donne
# l'alpha, la composante verte (perpendiculaire) disparaît, et le pixel prend la couleur du trait.
# Le cœur des objets (alpha proche de 1, loin du fond) garde sa couleur d'origine.
fond_pur = alpha < 0.03
pres_du_fond = cv2.dilate(fond_pur.astype(np.uint8), np.ones((7, 7), np.uint8)).astype(bool)
bande = pres_du_fond & ~fond_pur
coeur = ~pres_du_fond
# la couleur du trait : la teinte sombre la plus fréquente au cœur des objets (la médiane près du
# bord, essayée d'abord, attrapait des pixels déjà mélangés au magenta et donnait une frange violette)
sombres = img[coeur & (img.sum(axis=2) < 260)]
cases_q, nb = np.unique((sombres // 8).astype(int), axis=0, return_counts=True)
mode = cases_q[np.argmax(nb)]
trait = sombres[((sombres // 8).astype(int) == mode).all(axis=1)].mean(axis=0)
axe = trait - fond
proj = np.clip((diff @ axe) / (axe @ axe), 0, 1)
alpha = np.where(coeur, 1.0, np.where(bande, proj, 0.0))
couleur = np.where(bande[..., None], trait, couleur)
print("trait", trait.round())
rgba = np.dstack([couleur, alpha * 255]).round().astype(np.uint8)

out.mkdir(parents=True, exist_ok=True)
cw, ch = w / cols, h / rows
# une illustration déborde parfois sur la case voisine : on découpe par objet, pas par case.
# Chaque zone opaque connexe va à la case qui contient son centre ; les miettes sont ignorées.
masque = (rgba[..., 3] > 40).astype(np.uint8)
n, etiquettes, stats, centres = cv2.connectedComponentsWithStats(masque, connectivity=8)
case_de = {}
for e in range(1, n):
    if stats[e, cv2.CC_STAT_AREA] < 60:
        continue
    cx, cy = centres[e]
    case_de[e] = min(int(cy // ch), rows - 1) * cols + min(int(cx // cw), cols - 1)
for k, nom in enumerate(noms):
    miens = [e for e, c in case_de.items() if c == k]
    if not miens:
        sys.exit(f"case vide : {nom}")
    a_moi = np.isin(etiquettes, miens)
    # garder aussi les pixels de bord faibles (alpha <= 40) collés à l'objet
    a_moi = cv2.dilate(a_moi.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool)
    ys, xs = np.where(a_moi & (rgba[..., 3] > 0))
    m = 4
    x0, x1 = max(xs.min() - m, 0), min(xs.max() + m + 1, w)
    y0, y1 = max(ys.min() - m, 0), min(ys.max() + m + 1, h)
    case = rgba[y0:y1, x0:x1].copy()
    case[..., 3] = np.where(a_moi[y0:y1, x0:x1], case[..., 3], 0)
    piece = Image.fromarray(case, "RGBA")
    piece.thumbnail((taille, taille), Image.LANCZOS)
    piece.save(out / f"{nom}.webp", quality=86, method=6)
    print(f"  {nom}: {piece.size[0]}x{piece.size[1]}")
print("fond", fond.round())
