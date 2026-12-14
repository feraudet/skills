"""Voie hybride : illustrations generees (composants d'une planche), texte en SVG vectoriel.

Pourquoi : le modele dessine bien les objets et mal les lettres (« étapé », « féchier icri »),
et une retouche ne corrige pas un mot. Ici le modele ne dessine plus une seule lettre : tout le
texte est du vrai texte SVG, net a tous les zooms, corrigeable dans un editeur, et le PDF
exporte embarque les polices.

Usage, depuis un script de schema (voir exemples/hybride-precedence-claude-md.py) :

    import sys; sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))  # depuis exemples/
    from svg_hybride import Toile
    t = Toile(1600, 1080, fond="#E9EEF2")
    t.texte(60, 72, "Titre", taille=40, poids=700)
    t.img("origami-dossier-corail", 60, 200, 80, 70)
    t.exporter(Path("~/Desktop/mon-schema").expanduser())   # .svg, .pdf, @2x.png

Les noms d'images designent engine/assets/props/<nom>.png, comme illus:/bg: du moteur.
"""
import base64
import re
import subprocess
from html import escape
from pathlib import Path

PROPS = Path(__file__).resolve().parent.parent / "engine" / "assets" / "props"
TEXTURES = PROPS.parent / "textures"
ICONES = PROPS.parent / "icones"
try:
    import json as _json
    _COULEURS_MARQUES = _json.loads((ICONES / "marques" / "couleurs.json").read_text())
except (OSError, ValueError):
    _COULEURS_MARQUES = {}


def _data_uri(chemin):
    mime = "image/jpeg" if chemin.suffix.lower() in (".jpg", ".jpeg") else "image/png"
    return f"data:{mime};base64," + base64.b64encode(chemin.read_bytes()).decode()

SANS = "'Avenir Next', 'Helvetica Neue', Arial, sans-serif"
MONO = "'SF Mono', Menlo, Consolas, monospace"


class Toile:
    def __init__(self, largeur, hauteur, fond="#FFFFFF", encre="#222222"):
        self.w, self.h, self.encre = largeur, hauteur, encre
        self.morceaux = [f'<rect width="{largeur}" height="{hauteur}" fill="{fond}"/>']

    def texture(self, nom, x=0, y=0, w=None, h=None, ratio="xMidYMid slice"):
        """Une texture generee (engine/assets/textures/<nom>.jpg) posee en aplat : un fond de
        vitrail, de papier, de tableau. Elle couvre toute la toile par defaut, rognee plutot
        que deformee."""
        chemin = TEXTURES / f"{nom}.jpg"
        w, h = w or self.w, h or self.h
        self.morceaux.append(f'<image x="{x}" y="{y}" width="{w}" height="{h}" '
                             f'preserveAspectRatio="{ratio}" href="{_data_uri(chemin)}"/>')

    def motif(self, ident, nom, taille=512):
        """Declare une texture comme motif de remplissage, puis s'emploie en
        fond="url(#ident)" dans cadre() : chaque carte prend alors la matiere (verre, papier)
        tout en gardant la forme et la position calculees par le script."""
        chemin = TEXTURES / f"{nom}.jpg"
        self.morceaux.insert(1, f'<defs><pattern id="{ident}" patternUnits="userSpaceOnUse" '
                                f'width="{taille}" height="{taille}"><image width="{taille}" '
                                f'height="{taille}" href="{_data_uri(chemin)}"/></pattern></defs>')
        return f"url(#{ident})"

    def brut(self, svg):
        """Un element SVG ecrit a la main, pour ce que les aides ne couvrent pas."""
        self.morceaux.append(svg)

    def img(self, nom, x, y, w, h, ratio="xMidYMid meet", rotation=0):
        """Un composant embarque en base64 : le SVG reste un fichier unique, qui voyage seul.
        rotation, en degres, tourne l'image autour de son centre : une seule fleche generee
        sert alors dans les quatre directions, sans nouvel appel."""
        chemin = PROPS / f"{nom}.png"
        if not chemin.exists():
            # Meme regle que le moteur : une image absente se signale, elle ne casse pas le rendu.
            print(f"[svg_hybride] composant absent, ignore : {chemin}")
            return
        data = base64.b64encode(chemin.read_bytes()).decode()
        tourne = f' transform="rotate({rotation} {x + w / 2} {y + h / 2})"' if rotation else ""
        self.morceaux.append(f'<image x="{x}" y="{y}" width="{w}" height="{h}" '
                             f'preserveAspectRatio="{ratio}"{tourne} '
                             f'href="data:image/png;base64,{data}"/>')

    def texte(self, x, y, lignes, taille=21, poids=500, coul=None, police=SANS, ancre="start",
              inter=1.3, rotation=0):
        """Une ou plusieurs lignes, centrees verticalement sur y. Le retour a la ligne est
        manuel : SVG ne coupe pas le texte, et une coupure choisie se relit mieux."""
        if isinstance(lignes, str):
            lignes = [lignes]
        coul = coul or self.encre
        h = taille * inter
        y0 = -h * (len(lignes) - 1) / 2 + taille * 0.35
        tsp = "".join(f'<tspan x="0" y="{y0 + i * h:.1f}">{escape(l)}</tspan>'
                      for i, l in enumerate(lignes))
        self.morceaux.append(
            f'<text transform="translate({x} {y}) rotate({rotation})" font-family="{police}" '
            f'font-size="{taille}" font-weight="{poids}" fill="{coul}" text-anchor="{ancre}">'
            f'{tsp}</text>')

    def icone(self, nom, x, y, taille, coul=None):
        """Une icone officielle d'engine/assets/icones/, par « famille/nom » : azure/container-apps-environments,
        aws/aws-lambda, marques/github. Les icones Azure et AWS gardent leurs couleurs d'origine,
        c'est ce qui les rend reconnaissables. Une marque (simple-icons, monochrome) prend `coul`,
        par defaut sa couleur officielle lue dans marques/couleurs.json.
        Embarquee en data URI SVG : le fichier reste unique et vectoriel."""
        chemin = ICONES / f"{nom}.svg"
        if not chemin.exists():
            print(f"[svg_hybride] icone absente, ignoree : {chemin}")
            return
        svg = chemin.read_text(encoding="utf-8")
        if nom.startswith("marques/"):
            coul = coul or "#" + _COULEURS_MARQUES.get(chemin.stem, "2C3E50")
            svg = svg.replace("<svg ", f'<svg fill="{coul}" ', 1)
        data = base64.b64encode(svg.encode()).decode()
        self.morceaux.append(f'<image x="{x}" y="{y}" width="{taille}" height="{taille}" '
                             f'href="data:image/svg+xml;base64,{data}"/>')

    def icone_composee(self, glyphe, x, y, taille, fond="#01A88D"):
        """Une icone au format AWS pour un service qui n'en a pas : un carre de la couleur de
        categorie (#01A88D Machine Learning, #E7157B Management, #DD344C Security, #ED7100
        Compute) et un glyphe generique du paquet officiel (aws/<glyphe>.svg, 48x48) passe en
        blanc, a 70 % de la tuile comme sur les icones officielles."""
        chemin = ICONES / "aws" / f"{glyphe}.svg"
        if not chemin.exists():
            print(f"[svg_hybride] glyphe absent, ignore : {chemin}")
            return
        svg = re.sub(r'fill="#(?!FFFFFF)[0-9A-Fa-f]{6}"', 'fill="#FFFFFF"', chemin.read_text(encoding="utf-8"))
        data = base64.b64encode(svg.encode()).decode()
        g = taille * 0.7
        self.morceaux.append(f'<rect x="{x}" y="{y}" width="{taille}" height="{taille}" fill="{fond}"/>'
                             f'<image x="{x + (taille - g) / 2}" y="{y + (taille - g) / 2}" width="{g}" height="{g}" '
                             f'href="data:image/svg+xml;base64,{data}"/>')

    def ligne(self, x1, y1, x2, y2, coul="#C9D2DC", ep=1.5, tirets=None):
        d = f' stroke-dasharray="{tirets}"' if tirets else ""
        self.morceaux.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{coul}" '
                             f'stroke-width="{ep}"{d}/>')

    def chemin(self, d, coul=None, ep=2, tirets=None, remplissage="none"):
        t = f' stroke-dasharray="{tirets}"' if tirets else ""
        self.morceaux.append(f'<path d="{d}" fill="{remplissage}" stroke="{coul or self.encre}" '
                             f'stroke-width="{ep}"{t}/>')

    def cadre(self, x, y, w, h, fond="none", trait=None, ep=1.5, rayon=14, tirets=None):
        t = f' stroke-dasharray="{tirets}"' if tirets else ""
        s = f' stroke="{trait}" stroke-width="{ep}"' if trait else ""
        self.morceaux.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rayon}" '
                             f'fill="{fond}"{s}{t}/>')

    def svg(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
                f'viewBox="0 0 {self.w} {self.h}">' + "".join(self.morceaux) + "</svg>")

    def exporter(self, base):
        """Ecrit base.svg, puis base.pdf (vectoriel, polices embarquees) et le PNG en 2x (suffixe @2x) via
        rsvg-convert. Le PDF est le livrable : le SVG depend des polices du poste qui l'ouvre."""
        base = Path(base)
        base.parent.mkdir(parents=True, exist_ok=True)
        svg = base.with_suffix(".svg")
        svg.write_text(self.svg(), encoding="utf-8")
        sorties = [svg]
        for args, cible in (([ "-f", "pdf"], base.with_suffix(".pdf")),
                            (["-z", "2"], base.parent / f"{base.name}@2x.png")):
            r = subprocess.run(["rsvg-convert", *args, str(svg), "-o", str(cible)],
                               capture_output=True, text=True)
            if r.returncode != 0:
                raise SystemExit(f"rsvg-convert a echoue sur {cible.name} : {r.stderr.strip()}")
            sorties.append(cible)
        for s in sorties:
            print(s)
        return sorties
