#!/usr/bin/env python3
"""Tableau à croix « sans / avec », charte main-levee, tout en SVG (texte et symboles exacts).

Pourquoi la voie hybride : sur MAI, un tableau de douze lignes à deux colonnes de symboles
sort avec des lignes en charabia ET des coches inversées (mesuré le 2026-09-26, deux tirages
sur deux). Dans un tableau à croix, le symbole est l'information : il doit être exact.

Trois symboles : True = coche verte, None = demi-rond ambre (« en partie »), False = croix.
Une entrée d'une seule chaîne est un intercalaire de section. La hauteur se calcule.
Le « en partie » existe pour ne pas mentir : une croix sur ce que l'existant fait à moitié
est la faute qu'un lecteur qui connaît l'outil relève en premier.

Usage : hybride-tableau-croix.py <base de sortie sans extension>
Pour un autre sujet, ne changer que TITRE, COLONNES, LIGNES, NOTE et BANDEAU.
"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from svg_hybride import Toile  # noqa: E402

TITRE = "Nos modules : sans et avec plateforme agentique"
COLONNES = ("Ce qu'on sait faire", "Sans plateforme", "Avec la plateforme")
P = None  # en partie
LIGNES = [
    "Le socle",
    ("Une seule clé d'API LLM, aucun secret dans les repos", False, True),
    ("Tester et corriger avant d'ouvrir la PR", P, True),
    ("Budget et coupe-circuit par tâche", P, True),
    ("Jeu d'évaluation avant chaque changement de modèle", False, True),
    ("Mémoire et feedback loop", False, True),
    "Sur toute la flotte",
    ("Changer plusieurs modules dans le bon ordre", False, True),
    ("Campagnes sur N modules, avec suivi", False, True),
    ("Simulation avant une campagne", False, True),
    ("Veille sur Terraform et les providers", False, True),
    ("Alignement des modules sur le template", False, True),
    ("Release après merge", False, True),
    ("Notes de version pour les consommateurs", False, True),
    ("Hygiène du parc et fin de vie d'un module", False, True),
    "Sécurité et qualité",
    ("Règles de sécurité qu'un module ne peut pas couper", False, True),
    ("Audit planifié de toute la flotte, qui ouvre les issues", P, True),
    ("Vulnérabilités du scanner transformées en PR", False, True),
    ("Dossier de preuve pour la sécurité", False, True),
    ("Écriture des tests manquants", False, True),
    ("Doc toujours à jour", P, True),
    "Avec l'équipe et les utilisateurs",
    ("Tri des issues entrantes", P, True),
    ("Notifications dans le chat d'équipe", False, True),
    ("Dashboard et indicateurs de la flotte", False, True),
    "Déjà là des deux côtés",
    ("Review de chaque PR Terraform", True, True),
    ("Support de premier niveau, via les issues", True, True),
    ("Le demandeur valide l'analyse avant le code", True, True),
    "Là où l'existant gagne",
    ("Déjà en production sur tous les modules", True, False),
    ("Rien à héberger ni à opérer", True, False),
]
NOTE = "À vérifier : la passerelle LLM sert-elle l'API de l'Agent SDK ?"
BANDEAU = "Objectif : 99 % du MCO et du MCS de nos modules fait par un agent."

MAIN = "'Chalkboard SE', 'Noteworthy', 'Marker Felt', sans-serif"
CREME, ENCRE = "#FDF6E3", "#3B3A36"
ROSE, VERT, AMBRE, TEINTE, LAVANDE = "#E7B3AE", "#B5CCA6", "#F6DC9A", "#F7EDD5", "#DCD6EC"
CROIX, COCHE, PARTIEL = "#C0392B", "#27AE60", "#E39B1B"

hasard = random.Random(7)  # graine fixe : deux rendus identiques


def trembler(v, amp=1.6):
    return v + hasard.uniform(-amp, amp)


def trait(t, x1, y1, x2, y2, coul=ENCRE, ep=2.2, amp=1.6, tirets=None):
    """Un trait feutre : légèrement courbé, jamais parfaitement droit."""
    mx, my = (x1 + x2) / 2 + trembler(0, amp), (y1 + y2) / 2 + trembler(0, amp)
    d = f"M{trembler(x1, .8):.1f},{trembler(y1, .8):.1f} Q{mx:.1f},{my:.1f} {trembler(x2, .8):.1f},{trembler(y2, .8):.1f}"
    t.chemin(d, coul=coul, ep=ep, tirets=tirets)


def boite(t, x, y, w, h, fond=None, ep=2.4, tirets=None):
    if fond:
        t.cadre(x, y, w, h, fond=fond, trait="none", rayon=12)
    for a, b, c, d in ((x, y, x + w, y), (x + w, y, x + w, y + h),
                       (x + w, y + h, x, y + h), (x, y + h, x, y)):
        trait(t, a, b, c, d, ep=ep, tirets=tirets)


def croix(t, cx, cy, r=13):
    trait(t, cx - r, cy - r, cx + r, cy + r, coul=CROIX, ep=5, amp=2)
    trait(t, cx + r, cy - r, cx - r, cy + r, coul=CROIX, ep=5, amp=2)


def coche(t, cx, cy, r=14):
    d = (f"M{cx - r:.1f},{cy:.1f} Q{cx - r * .6:.1f},{cy + r * .4:.1f} {cx - r * .25:.1f},{cy + r * .8:.1f} "
         f"Q{cx + r * .3:.1f},{cy - r * .2:.1f} {cx + r * 1.1:.1f},{cy - r * 1.1:.1f}")
    t.chemin(d, coul=COCHE, ep=5.5)


def partiel(t, cx, cy, r=13):
    """Un rond à moitié rempli : « en partie », ni oui ni non."""
    t.chemin(f"M{cx:.1f},{cy - r:.1f} A{r},{r} 0 0 0 {cx:.1f},{cy + r:.1f} Z",
             coul="none", ep=0, remplissage=PARTIEL)
    t.chemin(f"M{cx:.1f},{cy - r:.1f} A{r},{r} 0 1 1 {cx - .1:.1f},{cy - r:.1f}", coul=PARTIEL, ep=3.5)


SYMBOLE = {True: coche, False: croix, None: partiel}


def main(base):
    W = 1600
    hh, hl, hs = 66, 46, 42
    corps = sum(hs if isinstance(e, str) else hl for e in LIGNES)
    yh = 130
    H = yh + hh + corps + 250
    t = Toile(W, H, fond=CREME, encre=ENCRE)
    t.texte(W / 2, 78, TITRE, taille=44, poids=700, police=MAIN, ancre="middle")
    trait(t, 205, 113, 1395, 111, ep=3, amp=2)

    x0, x1, x2, x3 = 60, 980, 1260, 1540
    t.cadre(x0, yh, x1 - x0, hh, fond=AMBRE, trait="none", rayon=12)
    t.cadre(x1, yh, x2 - x1, hh, fond=ROSE, trait="none", rayon=0)
    t.cadre(x2, yh, x3 - x2, hh, fond=VERT, trait="none", rayon=12)
    t.texte(x0 + 24, yh + 34, COLONNES[0], taille=28, poids=700, police=MAIN)
    for (xa, xb), nom in zip(((x1, x2), (x2, x3)), COLONNES[1:]):
        t.texte((xa + xb) / 2, yh + 34, nom, taille=26, poids=700, police=MAIN, ancre="middle")

    y, pair = yh + hh, False
    for i, e in enumerate(LIGNES):
        if isinstance(e, str):
            # Intercalaire : toute la largeur, trait appuyé au-dessus, pas de symbole.
            t.cadre(x0 + 2, y + 2, x3 - x0 - 4, hs - 3, fond=LAVANDE, trait="none", rayon=4)
            if i:
                trait(t, x0 + 4, y, x3 - 4, y, ep=2.6, amp=1)
            t.texte(x0 + 24, y + 25, e, taille=22, poids=700, police=MAIN)
            y, pair = y + hs, False
            continue
        texte, sans, avec = e
        if pair:
            t.cadre(x0 + 3, y + 2, x1 - x0 - 3, hl - 4, fond=TEINTE, trait="none", rayon=4)
            t.cadre(x1 + 2, y + 2, x3 - x1 - 5, hl - 4, fond=TEINTE, trait="none", rayon=4)
        t.texte(x0 + 24, y + 24, texte, taille=22, police=MAIN)
        for (xa, xb), val in zip(((x1, x2), (x2, x3)), (sans, avec)):
            SYMBOLE[val](t, (xa + xb) / 2, y + hl / 2)
        y += hl
        pair = not pair
        suivant = LIGNES[i + 1] if i + 1 < len(LIGNES) else None
        if suivant is not None and not isinstance(suivant, str):
            trait(t, x0 + 8, y, x3 - 8, y, ep=1.1, amp=1.2, coul="#B9B1A0")
    boite(t, x0, yh, x3 - x0, y - yh)
    # Les séparateurs de colonnes s'arrêtent aux intercalaires : on les trace par tronçon.
    ya = yh
    yy = yh + hh
    for e in LIGNES:
        if isinstance(e, str):
            for xc in (x1, x2):
                trait(t, xc, ya, xc, yy, amp=.8)
            yy += hs
            ya = yy
        else:
            yy += hl
    for xc in (x1, x2):
        trait(t, xc, ya, xc, yy, amp=.8)
    trait(t, x0, yh + hh, x3, yh + hh, ep=2.6)

    # Légende, à gauche, sous le tableau.
    yl = y + 40
    for k, (val, mot) in enumerate(((True, "sait faire"), (None, "en partie"), (False, "ne sait pas"))):
        xl = x0 + 20 + k * 200
        SYMBOLE[val](t, xl, yl)
        t.texte(xl + 26, yl + 4, mot, taille=21, police=MAIN)

    # Le point non tranché, en pointillés : il ne doit pas ressembler au reste.
    yn = y + 12
    boite(t, 880, yn, 660, 58, ep=2, tirets="9 7")
    t.texte(912, yn + 37, "?", taille=36, poids=700, police=MAIN)
    t.texte(948, yn + 32, NOTE, taille=22, police=MAIN)

    yb = yn + 84
    t.cadre(x0, yb, x3 - x0, 66, fond=AMBRE, trait="none", rayon=16)
    boite(t, x0, yb, x3 - x0, 66, ep=2.4)
    t.texte(W / 2, yb + 37, BANDEAU, taille=30, poids=700, police=MAIN, ancre="middle")

    t.exporter(Path(base).expanduser())


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "~/Desktop/tableau-croix")
