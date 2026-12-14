#!/usr/bin/env python3
"""Voie hybride : « Étendre Claude Code : qui fait quoi » (1 sur 2, suite : quand-choisir-quoi).

Faits tires de la doc, pages lues en entier le 2026-09-25 :
https://code.claude.com/docs/en/features-overview (tableaux « Context cost by feature »,
« Hook vs Skill »), .../skills (commandes fusionnees dans les skills), .../workflows.

usage: hybride-extensions-qui-fait-quoi.py [base_de_sortie]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from svg_hybride import Toile  # noqa: E402

ARDOISE, GRIS, CORAIL = "#243447", "#8A94A3", "#E4572E"
W, H = 1800, 1100
DROITE = W - 60
t = Toile(W, H, fond="#E9EEF2", encre=ARDOISE)

t.texte(60, 70, "Étendre Claude Code : qui fait quoi", taille=42, poids=700)
t.texte(60, 118, "Les commandes /nom sont désormais des skills : un fichier .claude/commands/deploy.md "
                 "et un skill deploy créent le même /deploy.", taille=18, coul=GRIS)

# Colonnes
COLS = [("Mécanisme", 60), ("Ce que c’est", 440), ("Déclenché par", 830),
        ("Chargé quand", 1155), ("Coût en contexte", 1465)]
for titre, x in COLS:
    t.texte(x, 178, titre, taille=21, poids=700)
t.ligne(60, 202, DROITE, 202, ARDOISE, 2)

TOP, PAS = 208, 106
lignes = [
    ("origami-document", "CLAUDE.md", None,
     ["Consignes permanentes", "du projet"], "Automatique", "Au démarrage",
     ["À chaque requête", "(rester sous 200 lignes)"]),
    ("origami-livre", "Skill", "commandes /nom comprises",
     ["Savoir-faire ou procédure", "chargé à la demande"],
     ["Toi (/nom), ou Claude", "d’après sa description"],
     ["Description au démarrage,", "contenu à l’usage"], ["Faible : seules les", "descriptions restent"]),
    ("origami-bateau", "Subagent", None,
     ["Travailleur isolé", "qui rend un résumé"], "Claude ou toi", "Quand il est lancé",
     ["Isolé : seul le résumé", "revient"]),
    ("origami-flottille", "Workflow dynamique", None,
     ["Script qui lance des dizaines", "d’agents en arrière-plan"],
     ["Claude, quand tu", "le demandes"], "Quand il est lancé", ["Isolé : un seul", "résultat revient"]),
    ("origami-prise", "MCP", None,
     ["Connexion à un service", "externe (base, Slack…)"],
     ["Claude, quand il", "appelle un outil"], ["Noms d’outils au démarrage,", "schémas à l’usage"],
     ["Faible tant qu’aucun", "outil ne sert"]),
    ("origami-eclair", "Hook", "le seul garanti",
     ["Script lancé à un", "événement du cycle"], ["Le harness, à chaque", "événement, sans exception"],
     ["Rien : il tourne", "à côté de Claude"], ["Zéro, sauf s’il", "renvoie une sortie"]),
    ("origami-boite", "Plugin", "l’emballage",
     ["Paquet de skills, hooks,", "subagents et MCP"], "Installé via /plugin",
     "Selon son contenu", "Celui de son contenu"),
]
for i, (icone, nom, sous, *cellules) in enumerate(lignes):
    cy = TOP + PAS * i + PAS / 2
    if i:
        t.ligne(60, TOP + PAS * i, DROITE, TOP + PAS * i)
    t.img(icone, 60, cy - 34, 72, 68)
    if sous:
        t.texte(150, cy - 12, nom, taille=23, poids=700)
        t.texte(150, cy + 16, sous, taille=16, coul=CORAIL if nom == "Hook" else GRIS,
                poids=600 if nom == "Hook" else 500)
    else:
        t.texte(150, cy, nom, taille=23, poids=700)
    for (_, x), cel in zip(COLS[1:], cellules):
        t.texte(x, cy, cel, taille=19)
BAS = TOP + PAS * len(lignes)
t.ligne(60, BAS, DROITE, BAS, ARDOISE, 2)

# Bandeau : la phrase de la doc qui tranche entre consigne et garantie
BT, BB = BAS + 36, BAS + 94
t.brut(f'<polygon points="60,{BT} {DROITE},{BT} {DROITE},{BB} 60,{BB}" fill="{ARDOISE}"/>')
t.brut(f'<polygon points="60,{BT} 90,{BT} 60,{BT + 30}" fill="#3A4B63"/>')
t.brut(f'<polygon points="{DROITE},{BB} {DROITE - 30},{BB} {DROITE},{BB - 30}" fill="#3A4B63"/>')
t.texte(W / 2, (BT + BB) / 2, "CLAUDE.md et skills demandent, un hook garantit.",
        taille=28, poids=600, coul="#FFFFFF", ancre="middle")

sortie = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "Desktop/extensions-claude-code/qui-fait-quoi"
t.exporter(sortie.expanduser())
