#!/usr/bin/env python3
"""Decoupe une planche de composants en fichiers PNG separes, un par case.

Pourquoi une planche plutot que N generations : il n'y a pas de graine, donc deux images
generees separement n'ont pas le meme trait, la meme epaisseur ni le meme grain. Tout
generer d'un coup donne un style coherent par construction, et le decoupage est ensuite du
calcul, pas du hasard.

Le recadrage se fait sur le canal ALPHA de chaque case, pas sur ses bords : le modele ne
centre pas ses objets au pixel, et une decoupe en parts egales laisserait des marges
inegales. On coupe large, puis on resserre sur ce qui est reellement dessine.
"""

from __future__ import annotations

import argparse
import pathlib
import sys

try:
    from PIL import Image
except ImportError:
    sys.exit("Pillow est requis: uv pip install pillow")


def decoupe(source: pathlib.Path, colonnes: int, lignes: int, sortie: pathlib.Path,
            noms: list[str], marge: int = 6, seuil: int = 8) -> list[pathlib.Path]:
    im = Image.open(source)
    if im.mode != "RGBA":
        sys.exit(f"{source.name} n'a pas de canal alpha: regenerer avec --background transparent")
    largeur, hauteur = im.size
    pas_x, pas_y = largeur // colonnes, hauteur // lignes
    ecrits: list[pathlib.Path] = []
    sortie.mkdir(parents=True, exist_ok=True)

    for index in range(colonnes * lignes):
        ligne, colonne = divmod(index, colonnes)
        case = im.crop((colonne * pas_x, ligne * pas_y, (colonne + 1) * pas_x, (ligne + 1) * pas_y))
        # `getbbox` sur un masque seuille: sous le seuil, les pixels quasi transparents que
        # le modele laisse autour d'un trait ne comptent pas comme du dessin, sinon la boite
        # engloberait toute la case et le recadrage ne servirait a rien.
        masque = case.getchannel("A").point(lambda v: 255 if v > seuil else 0)
        boite = masque.getbbox()
        if boite is None:
            print(f"  case {index + 1}: vide, ignoree", file=sys.stderr)
            continue
        g, h, d, b = boite
        objet = case.crop((max(0, g - marge), max(0, h - marge),
                           min(pas_x, d + marge), min(pas_y, b + marge)))
        nom = noms[index] if index < len(noms) else f"case-{index + 1}"
        cible = sortie / f"{nom}.png"
        objet.save(cible)
        ecrits.append(cible)
        print(f"  {nom}: {objet.size[0]}x{objet.size[1]}")
    return ecrits


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("planche")
    ap.add_argument("--colonnes", type=int, required=True)
    ap.add_argument("--lignes", type=int, required=True)
    ap.add_argument("--out", required=True, help="repertoire de sortie")
    ap.add_argument("--noms", default="", help="noms des cases, separes par des virgules, dans l'ordre de lecture")
    args = ap.parse_args()
    noms = [n.strip() for n in args.noms.split(",") if n.strip()]
    fichiers = decoupe(pathlib.Path(args.planche), args.colonnes, args.lignes,
                       pathlib.Path(args.out), noms)
    print(f"  {len(fichiers)} composant(s) ecrit(s)")


if __name__ == "__main__":
    main()
