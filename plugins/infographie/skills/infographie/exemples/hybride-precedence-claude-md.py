#!/usr/bin/env python3
"""Exemple de la voie hybride : « CLAUDE.md, AGENTS.md et settings : qui lit quoi, qui gagne ».

Pliages origami tires de engine/assets/planches/origami.png (une seule generation), tout le
texte en SVG. Regles verifiees le 2026-09-24 dans la doc Claude Code, page lue en entier :
https://code.claude.com/docs/en/memory (CLAUDE.md, AGENTS.md), .../settings, .../permissions.

usage: hybride-precedence-claude-md.py [base_de_sortie]   (defaut ~/Desktop/precedence-claude-md/hybride)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from svg_hybride import MONO, Toile  # noqa: E402

ARDOISE, GRIS, PANNEAU = "#243447", "#8A94A3", "#F3F6F9"
W, H = 1800, 1080
DROITE = W - 60
t = Toile(W, H, fond="#E9EEF2", encre=ARDOISE)

t.texte(60, 72, "CLAUDE.md, AGENTS.md et settings : qui lit quoi, qui gagne", taille=40, poids=700)

# En-tetes : trois colonnes de fichiers apres les emplacements
COL_M, COL_A, COL_D = 725, 1105, 1425
T = 19  # taille du texte des cellules
t.texte(60, 150, "Emplacement", taille=24, poids=700)
t.img("origami-document", COL_M, 128, 34, 44)
t.texte(COL_M + 46, 150, "CLAUDE.md", taille=24, poids=700)
t.img("origami-document", COL_A, 118, 34, 44)
t.texte(COL_A + 46, 140, "AGENTS.md", taille=24, poids=700)
t.texte(COL_A + 46, 166, "si aucun CLAUDE.md au-dessus", taille=15, coul=GRIS)
t.img("origami-engrenage", COL_D, 130, 40, 40)
t.texte(COL_D + 50, 150, "settings.json", taille=24, poids=700)
t.ligne(60, 182, DROITE, 182, ARDOISE, 2)

# Tableau de cinq lignes
TOP, PAS = 190, 104
centre = [TOP + PAS * i + PAS / 2 for i in range(5)]
for i in range(1, 5):
    t.ligne(60, TOP + PAS * i, DROITE, TOP + PAS * i)
BAS_TABLEAU = TOP + PAS * 5
t.ligne(60, BAS_TABLEAU, DROITE, BAS_TABLEAU, ARDOISE, 2)

# Emplacements : deux hors projet, puis l'arbre
DW, DH = 80, 70
for (nom, x, label), cy in zip([
    ("origami-dossier-corail", 60, "Managed"),
    ("origami-dossier-turquoise", 60, "~/.claude/"),
    ("origami-dossier-moutarde", 60, "~/work/"),
    ("origami-dossier-indigo", 110, "~/work/mon-repo/"),
    ("origami-dossier-gris", 160, "~/work/mon-repo/src/"),
], centre):
    t.img(nom, x, cy - DH / 2, DW, DH)
    if label == "Managed":
        # Niveau optionnel : il n'existe que si l'IT le deploie sur le poste.
        t.cadre(x - 5, cy - DH / 2 - 5, DW + 10, DH + 10, trait=ARDOISE, ep=1.2, rayon=6, tirets="4 4")
        t.texte(x + DW + 16, cy - 12, label, taille=19, police=MONO)
        t.texte(x + DW + 16, cy + 16, "optionnel, si l'IT le déploie", taille=16, coul=GRIS)
    else:
        t.texte(x + DW + 16, cy, label, taille=19, police=MONO)

bx, by1, by2 = 410, centre[0] - 38, centre[1] + 38
t.chemin(f"M{bx - 12} {by1} H{bx} V{by2} H{bx - 12}", coul=GRIS, ep=1.5, tirets="5 5")
t.texte(bx + 12, (by1 + by2) / 2, ["hors", "du projet"], taille=17, coul=GRIS)

# Traits de l'arbre, a partir de ~/work/ seulement
for (px, py), (cx, cy) in [((82, centre[2] + DH / 2 - 4), (110, centre[3])),
                           ((132, centre[3] + DH / 2 - 4), (160, centre[4]))]:
    t.chemin(f"M{px} {py} V{cy} H{cx}")

fx = 110 + DW + 16
t.img("origami-fanion", fx, centre[3] - 42, 22, 30)
t.texte(fx + 28, centre[3] - 28, "vous êtes ici", taille=16, poids=600)

# La fleche : de la ligne 1 a la ligne 4, jamais jusqu'a src/ (charge a la demande)
haut, bas = centre[0] - 20, centre[3] + 30
fw = (bas - haut) * 189 / 354 * 0.7
FX = COL_M - 22 - fw
t.img("origami-fleche-bas", FX, haut, fw, bas - haut, ratio="none")
t.texte(FX - 16, (haut + bas) / 2, "chargés dans cet ordre, tout s’additionne",
        taille=17, poids=600, ancre="middle", rotation=-90)

# Trois colonnes de cellules : (texte, couleur) par ligne
colonnes = {
    COL_M: [(["S’il existe : toujours", "chargé, jamais exclu"], ARDOISE),
            ("Chargé au démarrage", ARDOISE),
            ("Chargé au démarrage", ARDOISE),
            (["Chargé au démarrage,", "lu en dernier"], ARDOISE),
            (["Chargé seulement quand", "Claude lit un fichier ici"], ARDOISE)],
    # AGENTS.md : pas d'equivalent managed ni user dans la doc ; ~/.claude/ n'est pas un parent.
    COL_A: [("Pas prévu", GRIS),
            ("Jamais lu", GRIS),
            ("Lu au démarrage", ARDOISE),
            ("Lu au démarrage", ARDOISE),
            (["Lu en lisant un fichier ici,", "si src/ n’a pas de CLAUDE.md"], ARDOISE)],
    COL_D: [("S’il existe : gagne toujours", ARDOISE),
            ("Lu, priorité la plus faible", ARDOISE),
            ("Jamais lu", GRIS),
            (["Lu : .claude/settings.json", "et settings.local.json"], ARDOISE),
            ("Jamais lu", GRIS)],
}
for x, cellules in colonnes.items():
    for (cel, coul), cy in zip(cellules, centre):
        t.texte(x, cy, cel, taille=T, coul=coul)

# Sous la colonne AGENTS.md : le reglage qui fait lire les deux
t.texte(COL_A, BAS_TABLEAU + 26, ["Pour lire les deux : « Project instructions »",
                                  "dans /config (réglage user, pas projet)"],
        taille=14, coul=GRIS, inter=1.25)

# Panneaux du bas
P_TOP, P_H = 768, 200
t.cadre(60, P_TOP, 800, P_H, fond=PANNEAU, trait=GRIS, tirets="7 6")
t.img("origami-question", 90, P_TOP + 36, 90, 128)
t.texte(210, P_TOP + P_H / 2, ["Si deux CLAUDE.md se contredisent,", "aucune règle ne tranche :",
                               "Claude choisit l’un des deux."], taille=23, inter=1.4)

PX = 900
t.cadre(PX, P_TOP, DROITE - PX, P_H, fond=PANNEAU, trait=ARDOISE)
t.texte(PX + 30, P_TOP + 32, "Priorité des settings (1 gagne)", taille=23, poids=700)
for i, p in enumerate(["Managed (si l'IT le déploie)", "Options de la ligne de commande",
                       ".claude/settings.local.json (perso)", ".claude/settings.json (partagé)",
                       "~/.claude/settings.json (user)"]):
    y = P_TOP + 68 + i * 28
    t.texte(PX + 34, y, str(i + 1), taille=19, poids=700)
    t.texte(PX + 62, y, p, taille=19)

# Bandeau, coins replies comme un papier plie
BT, BB = 990, 1045
t.brut(f'<polygon points="60,{BT} {DROITE},{BT} {DROITE},{BB} 60,{BB}" fill="{ARDOISE}"/>')
t.brut(f'<polygon points="60,{BT} 90,{BT} 60,{BT + 30}" fill="#3A4B63"/>')
t.brut(f'<polygon points="{DROITE},{BB} {DROITE - 30},{BB} {DROITE},{BB - 30}" fill="#3A4B63"/>')
t.texte(W / 2, (BT + BB) / 2, "CLAUDE.md s’empile, AGENTS.md sert s’il est seul, settings se fusionne.",
        taille=27, poids=600, coul="#FFFFFF", ancre="middle")

sortie = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "Desktop/precedence-claude-md/hybride"
t.exporter(sortie.expanduser())
