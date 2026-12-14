#!/usr/bin/env python3
"""Voie hybride : « Étendre Claude Code : quand choisir quoi » (2 sur 2, avant : qui-fait-quoi).

Les sept declencheurs viennent du tableau « Build your setup over time » de
https://code.claude.com/docs/en/features-overview, et la ligne workflow de
https://code.claude.com/docs/en/workflows (« When to use a workflow »), lus le 2026-09-25.

usage: hybride-extensions-quand-choisir.py [base_de_sortie]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from svg_hybride import Toile  # noqa: E402

ARDOISE, GRIS, CORAIL = "#243447", "#8A94A3", "#E4572E"
W, H = 1800, 1080
DROITE = W - 60
t = Toile(W, H, fond="#E9EEF2", encre=ARDOISE)

t.img("origami-panneau", 60, 30, 64, 76)
t.texte(140, 70, "Étendre Claude Code : quand choisir quoi", taille=42, poids=700)
t.texte(140, 112, "Ajouter chaque mécanisme quand son déclencheur apparaît, pas avant.",
        taille=19, coul=GRIS)

X_SI, X_FLECHE, X_ICONE, X_NOM = 60, 905, 1035, 1125
t.img("origami-ampoule", X_SI, 146, 30, 40)
t.texte(X_SI + 42, 168, "Quand tu constates que…", taille=21, poids=700)
t.texte(X_ICONE, 168, "Ajoute", taille=21, poids=700)
t.ligne(60, 196, DROITE, 196, ARDOISE, 2)

TOP, PAS = 202, 108
cas = [
    (["Claude se trompe deux fois sur la même", "convention ou la même commande"],
     "origami-document", "CLAUDE.md", "une règle chargée à chaque session"),
    (["Tu retapes le même prompt, ou tu recolles", "la même procédure pour la troisième fois"],
     "origami-livre", "Skill", "lancé par /nom, ou choisi par Claude"),
    (["Tu copies des données d’un outil", "que Claude ne voit pas"],
     "origami-prise", "MCP", "Claude y accède lui-même"),
    (["Une tâche annexe inonde la conversation", "de sorties que tu ne reliras pas"],
     "origami-bateau", "Subagent", "le travail reste à part, seul le résumé revient"),
    (["Le travail dépasse quelques subagents,", "ou tu veux des constats vérifiés"],
     "origami-flottille", "Workflow dynamique", "des dizaines d’agents pilotés par un script"),
    (["Ça doit arriver à chaque fois,", "sans avoir à le demander"],
     "origami-eclair", "Hook", "exécuté par le harness, pas interprété par Claude"),
    (["Tu veux partager tout ou partie de ce setup", "avec d’autres personnes ou d’autres repos"],
     "origami-boite", "Plugin", "un paquet installable, diffusé par un marketplace"),
]
for i, (si, icone, nom, pourquoi) in enumerate(cas):
    cy = TOP + PAS * i + PAS / 2
    if i:
        t.ligne(60, TOP + PAS * i, DROITE, TOP + PAS * i)
    t.texte(X_SI, cy, str(i + 1), taille=26, poids=700, coul=GRIS)
    t.texte(X_SI + 42, cy, si, taille=22)
    t.img("origami-fleche-droite", X_FLECHE, cy - 22, 110, 44)
    t.img(icone, X_ICONE, cy - 32, 70, 64)
    t.texte(X_NOM, cy - 13, nom, taille=25, poids=700, coul=CORAIL if nom == "Hook" else ARDOISE)
    t.texte(X_NOM, cy + 18, pourquoi, taille=19, coul=GRIS)
BAS = TOP + PAS * len(cas)
t.ligne(60, BAS, DROITE, BAS, ARDOISE, 2)

BT, BB = BAS + 30, BAS + 88
t.brut(f'<polygon points="60,{BT} {DROITE},{BT} {DROITE},{BB} 60,{BB}" fill="{ARDOISE}"/>')
t.brut(f'<polygon points="60,{BT} 90,{BT} 60,{BT + 30}" fill="#3A4B63"/>')
t.brut(f'<polygon points="{DROITE},{BB} {DROITE - 30},{BB} {DROITE},{BB - 30}" fill="#3A4B63"/>')
t.texte(W / 2, (BT + BB) / 2, "Une règle qui doit toujours tenir va dans un hook, pas dans une consigne.",
        taille=27, poids=600, coul="#FFFFFF", ancre="middle")

sortie = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.home() / "Desktop/extensions-claude-code/quand-choisir-quoi"
t.exporter(sortie.expanduser())
