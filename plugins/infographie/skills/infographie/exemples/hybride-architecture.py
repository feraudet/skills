#!/usr/bin/env python3
"""Schéma d'architecture, charte « architecture-icones » : icônes officielles Azure, AWS et
marques, texte exact, mise en page calculée. Aucun appel modèle.

Pourquoi pas MAI : un schéma d'architecture vit de ses icônes de service, et le modèle ne
doit jamais dessiner un logo (toujours approximatif). Ici chaque icône est le SVG officiel
(engine/assets/icones/), et chaque mot est du vrai texte.

Charte :
- page gris très clair, cartes blanches à fin liseré marine, ombre légère ;
- palette Corporate Blue : marine #2C3E50, bleu #3498DB (flèches), turquoise #1ABC9C
  (validations humaines), gris #95A5A6 (liens simples) ;
- orange #F39C12 en pointillés pour ce qui n'est pas tranché, et pour rien d'autre ;
- les icônes Azure et AWS gardent leurs couleurs d'origine, jamais recolorées.

Usage : hybride-architecture.py <base de sortie sans extension>
Exemple : une plateforme d'agents fictive, étape 1. Pour un autre schéma, copier le fichier
et ne changer que main().
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from svg_hybride import Toile  # noqa: E402

PAGE, MARINE, BLEU, TURQUOISE, GRIS, ORANGE = "#F4F6F8", "#2C3E50", "#3498DB", "#1ABC9C", "#95A5A6", "#F39C12"
BLANC, BLEU_PALE, LISERE = "#FFFFFF", "#EAF4FB", "#C9D3DC"


def ombre(t, x, y, w, h, r=12):
    t.cadre(x + 3, y + 4, w, h, fond="#DDE3E9", trait="none", rayon=r)


def panneau(t, x, y, w, h, titre, icone=None, fond=BLANC, bord=MARINE, ep=1.6):
    ombre(t, x, y, w, h)
    t.cadre(x, y, w, h, fond=fond, trait=bord, ep=ep, rayon=12)
    tx = x + 18
    if icone:
        t.icone(icone, x + 16, y + 14, 34)
        tx = x + 60
    t.texte(tx, y + 38, titre, taille=21, poids=700, coul=MARINE)


def carte(t, x, y, w, texte, icone=None, h=52, taille=17):
    t.cadre(x, y, w, h, fond=BLANC, trait=LISERE, ep=1.2, rayon=8)
    tx = x + 14
    if icone:
        t.icone(icone, x + 10, y + (h - 30) / 2, 30)
        tx = x + 50
    t.texte(tx, y + h / 2 + 6, texte, taille=taille, poids=500, coul=MARINE)


def fleche(t, x1, y1, x2, y2, coul=BLEU, ep=4):
    """Flèche droite ; la pointe touche (x2, y2)."""
    import math
    a = math.atan2(y2 - y1, x2 - x1)
    L = 14
    bx, by = x2 - L * math.cos(a), y2 - L * math.sin(a)
    t.ligne(x1, y1, bx, by, coul=coul, ep=ep)
    p1 = (x2, y2)
    p2 = (bx + 8 * math.sin(a), by - 8 * math.cos(a))
    p3 = (bx - 8 * math.sin(a), by + 8 * math.cos(a))
    t.chemin(f"M{p1[0]:.1f},{p1[1]:.1f} L{p2[0]:.1f},{p2[1]:.1f} L{p3[0]:.1f},{p3[1]:.1f} Z",
             coul=coul, ep=1, remplissage=coul)


def controle(t, x, y, texte, w=300):
    """Un point de validation humaine : pastille turquoise avec la personne."""
    t.cadre(x, y, w, 40, fond="#E8F8F5", trait=TURQUOISE, ep=1.6, rayon=20)
    t.icone("azure/users", x + 8, y + 6, 28)
    t.texte(x + 44, y + 26, texte, taille=15, poids=600, coul="#117A65")


def inconnu(t, x, y, w, h, texte, tx=None, ty=None):
    """Ce qui n'est pas tranché : pointillés orange et point d'interrogation."""
    t.cadre(x, y, w, h, fond="none", trait=ORANGE, ep=2.2, rayon=16, tirets="10 7")
    if texte:
        lx, ly = (tx if tx is not None else x + 24), (ty if ty is not None else y - 14)
        lw = len(texte) * 8.4 + 44
        t.cadre(lx, ly, lw, 30, fond="#FEF5E7", trait=ORANGE, ep=1.4, rayon=15)
        t.texte(lx + 14, ly + 21, "?", taille=18, poids=800, coul=ORANGE)
        t.texte(lx + 32, ly + 20, texte, taille=15, poids=600, coul="#9A6207")


def main(base):
    W, H = 1640, 1060
    t = Toile(W, H, fond=PAGE, encre=MARINE)
    t.texte(40, 58, "Plateforme d'agents : architecture de l'étape 1", taille=34, poids=800, coul=MARINE)
    t.cadre(40, 84, 120, 6, fond=BLEU, trait="none", rayon=3)

    # Gauche : ce qui déclenche
    gx, gy, gw = 40, 130, 330
    panneau(t, gx, gy, gw, 330, "Ce qui déclenche")
    for i, (ic, tx) in enumerate((("marques/github", "Webhooks GitHub"),
                                  ("marques/terraform", "Veille des dépendances"),
                                  ("azure/scheduler", "Horloge : tâches planifiées"),
                                  ("azure/dev-console", "CLI, API et MCP"))):
        carte(t, gx + 16, gy + 64 + i * 64, gw - 32, tx, ic)
    controle(t, gx + 14, gy + 350, "Le demandeur valide l'analyse")

    # Centre : orchestrateur
    cx, cy, cw, ch = 470, 130, 700, 250
    panneau(t, cx, cy, cw, ch, "Orchestrateur (Container App)", "azure/container-apps-environments",
            fond=BLEU_PALE, bord=BLEU, ep=2.2)
    cartes = (("azure/scheduler-job-collections", "Tâches et validations"),
              ("azure/cost-budgets", "Budget par tâche"),
              ("azure/foundry-models", "Relais LLM"),
              ("azure/dashboard", "Dashboard"))
    for i, (ic, tx) in enumerate(cartes):
        carte(t, cx + 24 + (i % 2) * 336, cy + 74 + (i // 2) * 76, 316, tx, ic, h=58)

    # Sessions, sous l'orchestrateur
    sx, sy, sw, sh = 470, 470, 700, 230
    panneau(t, sx, sy, sw, sh, "Sessions isolées, une par tâche", "azure/worker-container-app")
    for i, (ic, tx) in enumerate((("marques/claude", "Claude Agent SDK"),
                                  ("marques/terraform", "terraform, tflint, checkov"),
                                  ("azure/customer-lockbox-for-microsoft-azure", "Aucun secret durable"))):
        carte(t, sx + 24 + i * 222, sy + 76, 208, tx, ic, h=58, taille=14)
    for i in range(3):  # trois bacs à sable, un par tâche
        bx = sx + 24 + i * 222
        t.cadre(bx, sy + 150, 208, 56, fond="#E8F8F5", trait=TURQUOISE, ep=1.4, rayon=8, tirets="5 4")
        t.texte(bx + 104, sy + 184, f"tâche {i + 1}", taille=15, poids=600, coul="#117A65", ancre="middle")

    # Droite : ce qui en sort
    dx, dy, dw = 1270, 130, 330
    panneau(t, dx, dy, dw, 330, "Ce qui en sort")
    for i, (ic, tx) in enumerate((("marques/github", "Issues et PR sur les repos"),
                                  ("marques/github", "Repo central : règles, mémoire"),
                                  ("azure/cognitive-search", "Index de recherche"),
                                  ("azure/notification-hubs", "Notifications"))):
        carte(t, dx + 16, dy + 64 + i * 64, dw - 32, tx, ic)
    controle(t, dx + 14, dy + 350, "La sécurité valide les exceptions")
    controle(t, dx + 14, dy + 402, "L'équipe valide ce qui est appris")

    # Flèches principales
    fleche(t, gx + gw + 4, gy + 150, cx - 4, cy + 110)
    fleche(t, cx + cw / 2, cy + ch + 4, sx + sw / 2, sy - 4)
    t.texte(cx + cw / 2 + 14, cy + ch + 52, "lance", taille=17, poids=700, coul=BLEU)
    fleche(t, sx + sw + 4, sy + 90, dx - 4, dy + 190)

    # Bas : ce qu'ils utilisent
    by = 800
    t.cadre(40, by, W - 80, 200, fond=MARINE, trait="none", rayon=14)
    t.texte(64, by + 38, "Ce qu'ils utilisent", taille=21, poids=700, coul=BLANC)
    outils = (("azure/foundry-models", "Azure Foundry (Claude)"),
              ("azure/azure-database-postgresql-server", "Postgres : état des tâches"),
              ("azure/cognitive-search", "Index des documents"),
              ("azure/key-vaults", "Key Vault"),
              ("azure/application-insights", "Observabilité et MLflow"))
    ow = (W - 80 - 48 - 4 * 18) / 5
    for i, (ic, tx) in enumerate(outils):
        carte(t, 64 + i * (ow + 18), by + 70, ow, tx, ic, h=60, taille=16)
    # Deux outils sur la dernière carte : la seconde icône se pose en bout de carte.
    t.icone("marques/mlflow", 64 + 4 * (ow + 18) + ow - 42, by + 85, 30)
    # Liens simples : la base vers l'orchestrateur, les outils vers les sessions
    t.ligne(cx + 90, by, cx + 90, sy + sh, coul=GRIS, ep=2)
    t.ligne(sx + sw - 90, by, sx + sw - 90, sy + sh, coul=GRIS, ep=2)

    # Ce qui n'est pas tranché
    inconnu(t, cx - 26, cy - 34, cw + 52, sy + sh - cy + 60, "Réseau : à voir avec l'équipe réseau", ty=cy - 49)
    inconnu(t, 58, by + 62, ow + 12, 76, "Données en Europe", tx=58, ty=by + 146)

    t.exporter(Path(base).expanduser())


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "~/Desktop/architecture")
