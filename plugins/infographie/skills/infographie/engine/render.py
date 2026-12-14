#!/usr/bin/env python3
"""Rend un schema decrit en YAML vers un PNG, dans le theme demande.

Le pari de ce moteur : le TEXTE ne passe jamais par un modele d'image. Sept essais mesures
le 2026-08-19 ont montre qu'un modele tronque (`TypeSc`), invente (`Terraforrm`), abandonne
un element sur cinq sans le dire, et abime les accents. Ici le texte est du HTML, donc il
est exact par construction, le francais compris.

Ce qu'un modele apporte encore vit dans les THEMES, pas ici : un theme peut habiller les
blocs avec une planche d'images generee une fois et decoupee. Le moteur ne le sait pas.

Une seule structure, plusieurs styles : le meme YAML rendu dans n'importe quel theme.
"""

from __future__ import annotations

import argparse
import base64
import html
import math
import pathlib
import subprocess
import sys
import tempfile

import yaml

HERE = pathlib.Path(__file__).resolve().parent
THEMES = HERE / "themes"


ASSETS = HERE / "assets"
LOGOS = ASSETS / "logos"


def _logo(nom: str | None) -> str:
    """Le vrai logo de la marque, embarque depuis `assets/logos/<nom>.svg`.

    Les fichiers viennent de simple-icons, qui les publie en monochrome sur un seul chemin :
    la FORME est la vraie, la couleur est posee par le theme via `fill: currentColor`. Un
    carre de couleur ne trompe personne, un rendu monochrome de la vraie silhouette oui.

    Un logo absent rend une chaine vide plutot qu'une erreur : un schema doit pouvoir citer
    un langage dont on n'a pas encore l'icone.
    """
    if not nom:
        return ""
    fichier = LOGOS / f"{nom}.svg"
    if not fichier.is_file():
        return ""
    brut = fichier.read_text(encoding="utf-8")
    # On retire un eventuel `fill` fixe pour que `currentColor` du theme s'applique.
    return brut.replace('<svg ', '<svg fill="currentColor" ', 1).replace("\n", "")


PROPS = ASSETS / "props"


def _image(nom: str | None, classe: str) -> str:
    """Une image d'`assets/props/`, embarquee en base64 sous la classe demandee.

    Un seul repertoire pour toutes les images, quelle que soit leur taille: un composant
    decoupe d'une planche et une illustration pleine largeur sont la meme chose pour le
    moteur, et deux repertoires obligeraient a savoir lequel avant d'ecrire le YAML.

    Une image absente rend une chaine vide plutot qu'une erreur, comme `_logo`: un schema
    doit pouvoir citer une illustration qui n'est pas encore generee, et se rendre quand
    meme. C'est ce qui permet d'ecrire la structure d'abord et de payer les generations
    ensuite, en voyant ou elles manquent.
    """
    if not nom:
        return ""
    fichier = PROPS / f"{nom}.png"
    if not fichier.is_file():
        # Rendre vide, mais le DIRE. Un YAML qui nomme une illustration absente produit
        # sinon une image ou il manque quelque chose sans que rien ne l'annonce, et c'est
        # exactement le silence que ce projet proscrit ailleurs. L'avertissement va sur la
        # sortie d'erreur pour ne pas polluer le chemin du PNG, que la ligne de commande lit.
        print(f"[infographie] image absente, ignoree: assets/props/{nom}.png", file=sys.stderr)
        return ""
    donnees = base64.b64encode(fichier.read_bytes()).decode("ascii")
    return f'<img class="{classe}" alt="" src="data:image/png;base64,{donnees}">'


def _prop(nom: str | None) -> str:
    """Un composant de planche, embarque en base64.

    Embarque et non reference: le HTML est ecrit dans un repertoire temporaire, donc un
    chemin relatif casserait, et un chemin absolu rendrait le HTML intransportable. La page
    reste ainsi autonome, ce qui vaut aussi quand on l'ouvre a la main pour la mettre au
    point.

    Un composant absent rend une chaine vide plutot qu'une erreur: un schema doit pouvoir
    citer une case que la planche n'a pas encore.
    """
    return _image(nom, "prop")


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def render_card(item: dict) -> str:
    classes = ["card"] + (["dashed"] if item.get("dashed") else [])
    num = f'<span class="num">{esc(item["n"])}</span>' if item.get("n") else ""
    icon = f'<span class="icon">{esc(item["icon"])}</span>' if item.get("icon") else ""
    return f'<div class="{" ".join(classes)}">{num}<span class="label">{esc(item["card"])}</span>{icon}</div>'


def render_item(item: dict) -> str:
    if "card" in item:
        out = render_card(item)
        # La fleche appartient a la carte qui la SUIT, pas a celle qui la precede : sinon une
        # carte supprimee laisse une fleche pointant vers le vide, exactement le defaut vu
        # sur la v6 generee par le modele.
        return ('<div class="arrow">&darr;</div>' + out) if item.get("arrow") else out
    if "gate" in item:
        return f'<div class="gate"><span>{esc(item["gate"])}</span></div>'
    if "inconnu" in item:
        # Ce que le schema ne sait pas, dessine plutot que comble.
        #
        # C'est la seule construction qui dit une absence. Sans elle, un schema comble ses
        # trous en silence et devient une fiction qui a l'air sure : le lecteur ne peut plus
        # distinguer ce qui est etabli de ce qui a ete suppose pour que le dessin tienne.
        # C'est la meme regle que le reste du travail applique au code, ou un defaut se
        # signale au lieu de se replier sur une valeur par defaut.
        #
        # Elle porte un point d'interrogation et non une croix : une croix dit « ceci ne
        # marche pas », quand ce qu'on veut dire est « ceci n'est pas tranche ».
        return f'<div class="inconnu"><span class="marque">?</span><span class="label">{esc(item["inconnu"])}</span></div>'
    if "note" in item:
        return f'<div class="note">{esc(item["note"])}</div>'
    if "zone" in item:
        return f'<div class="zone-label">{esc(item["zone"])}</div>'
    if "legend" in item:
        parts = "".join(
            f'<span class="leg {esc(e.get("level", "info"))}"><i></i>{esc(e["label"])}</span>'
            for e in item["legend"]
        )
        return f'<div class="legend">{parts}</div>'
    if "chips" in item:
        parts = "".join(
            f'<div class="chip"><span class="chip-icon {esc(c.get("icon", ""))}">'
            f'{_prop(c.get("icon")) or _logo(c.get("icon"))}</span>'
            f'<span class="chip-label">{esc(c["label"])}</span></div>'
            for c in item["chips"]
        )
        return f'<div class="chips">{parts}</div>'
    raise SystemExit(f"item inconnu: {sorted(item)}")


def render_radial(block: dict) -> str:
    """Un centre, et des anneaux de noeuds autour de lui.

    Le hub-et-rayons est l'une des trois formes de diagramme les plus frequentes, et c'est
    la seule que des colonnes ne savent pas exprimer: elle dit un ENTOURAGE, la ou une
    colonne dit une suite. Pour un dispositif de garde, la difference porte tout le sens.

    Les positions sont calculees ici, en Python, et posees en absolu. Les repartir en CSS
    demanderait des transformations par noeud que personne ne relit, et le nombre de noeuds
    n'est connu qu'a la lecture du YAML.

    Premier noeud en haut, puis dans le sens horaire: c'est l'ordre dans lequel un lecteur
    parcourt un cercle, donc l'ordre du YAML se retrouve a l'image.
    """
    taille = int(block.get("size", 900))
    rayons = block.get("radii") or [0.30, 0.46]
    parties: list[str] = []

    for index, anneau in enumerate(block.get("rings", [])):
        # La taille de l'anneau se calcule ICI, pas dans le CSS: seul le YAML connait les
        # rayons, et un theme qui les figerait ne dessinerait que les deux premiers cercles.
        # Mesure le 2026-08-20: quatre anneaux demandes, deux traces.
        rayon = (rayons[index] if index < len(rayons) else 0.46) * taille
        cote = f"{2 * rayon:.0f}px"
        parties.append(
            f'<div class="ring ring-{index + 1}" style="width:{cote};height:{cote}"></div>'
        )
        # Le libelle de l'anneau, pose en haut a gauche plutot que sur un noeud: les noeuds
        # partent du haut et se repartissent regulierement, donc -135 degres reste libre
        # tant qu'un anneau porte 4, 6 ou 8 elements. Sans libelle, trois cercles
        # concentriques ne disent pas ce qui les distingue.
        if anneau.get("label"):
            rayon = (rayons[index] if index < len(rayons) else 0.46) * taille
            vise = math.radians(float(anneau.get("label_at", -135)))
            x = taille / 2 + rayon * math.cos(vise)
            y = taille / 2 + rayon * math.sin(vise)
            parties.append(
                f'<div class="ring-label" style="left:{x:.0f}px;top:{y:.0f}px">'
                f'{esc(anneau["label"])}</div>'
            )

    centre = block.get("centre") or {}
    interieur = "".join(
        [
            _prop(centre.get("prop")),
            f'<span class="centre-label">{esc(centre["label"])}</span>' if centre.get("label") else "",
            f'<span class="centre-sub">{esc(centre["sub"])}</span>' if centre.get("sub") else "",
        ]
    )
    parties.append(f'<div class="centre">{interieur}</div>')

    for index, anneau in enumerate(block.get("rings", [])):
        elements = anneau.get("items", [])
        if not elements:
            continue
        rayon = (rayons[index] if index < len(rayons) else 0.46) * taille
        for rang, element in enumerate(elements):
            # `start` decale l'anneau. Sans lui, deux anneaux de meme cardinalite placent
            # leurs noeuds aux memes angles, et se percutent la ou les rayons se
            # rapprochent. Mesure le 2026-08-20 sur la premiere version a quatre ceintures:
            # les libelles gauche et droite se chevauchaient, illisibles.
            depart = math.radians(float(anneau.get("start", 0)))
            angle = -math.pi / 2 + depart + 2 * math.pi * rang / len(elements)
            x = taille / 2 + rayon * math.cos(angle)
            y = taille / 2 + rayon * math.sin(angle)
            accent = esc(element.get("accent", "neutral"))
            corps = "".join(
                [
                    _prop(element.get("prop")),
                    f'<span>{esc(element["label"])}</span>' if element.get("label") else "",
                ]
            )
            parties.append(
                f'<div class="node {accent}" style="left:{x:.0f}px;top:{y:.0f}px">{corps}</div>'
            )

    # Les fleches. Sans elles, un anneau de pastilles dit un ENTOURAGE et non un CYCLE:
    # rien n'indique par ou commencer ni dans quel sens tourner, et le lecteur y voit une
    # liste disposee en rond. Elles ne sont donc pas un ornement, elles sont ce qui fait la
    # difference entre les deux formes.
    #
    # Tracees en SVG plutot qu'en CSS: un arc oriente entre deux points quelconques n'a pas
    # d'equivalent en bordures et en transformations, et l'angle depend du nombre de noeuds,
    # que seul le YAML connait. Chaque arc est raccourci aux deux bouts (`marge`) pour ne pas
    # passer sous les pastilles, dont la largeur depend du texte et n'est pas calculable ici.
    if block.get("arrows") and block.get("rings"):
        anneau = block["rings"][0]
        elements = anneau.get("items", [])
        if len(elements) > 1:
            rayon = rayons[0] * taille
            depart = math.radians(float(anneau.get("start", 0)))
            pas = 2 * math.pi / len(elements)
            # La marge est ANGULAIRE et proportionnelle au pas: sur peu de noeuds les arcs
            # sont longs et une marge fixe les laisserait toucher les pastilles; sur
            # beaucoup de noeuds elle les ferait disparaitre entierement.
            marge = pas * float(block.get("arrow_gap", 0.28))
            chemins = []
            for rang in range(len(elements)):
                a1 = -math.pi / 2 + depart + pas * rang + marge
                a2 = -math.pi / 2 + depart + pas * (rang + 1) - marge
                x1 = taille / 2 + rayon * math.cos(a1)
                y1 = taille / 2 + rayon * math.sin(a1)
                x2 = taille / 2 + rayon * math.cos(a2)
                y2 = taille / 2 + rayon * math.sin(a2)
                chemins.append(
                    f'<path d="M {x1:.1f} {y1:.1f} A {rayon:.1f} {rayon:.1f} 0 0 1 '
                    f'{x2:.1f} {y2:.1f}" marker-end="url(#pointe)"/>'
                )
            parties.insert(
                0,
                f'<svg class="radial-arrows" width="{taille}" height="{taille}" '
                f'viewBox="0 0 {taille} {taille}">'
                '<defs><marker id="pointe" viewBox="0 0 10 10" refX="9" refY="5" '
                'markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
                '<path d="M 0 0 L 10 5 L 0 10 z"/></marker></defs>'
                + "".join(chemins)
                + "</svg>",
            )

    return f'<div class="radial" style="width:{taille}px;height:{taille}px">{"".join(parties)}</div>'


def render_block(block: dict) -> str:
    kind = block.get("type")
    if kind == "columns":
        inner = "".join(render_block(b) for b in block["of"])
        return f'<div class="columns">{inner}</div>'
    if kind == "radial":
        return render_radial(block)
    # Une bande pleine largeur. Le seul bloc qui ne porte aucun texte: ce qu'une image large
    # apporte est un souffle entre deux paves, et une legende dessus la ferait relire comme
    # un schema. Ce qu'elle doit dire s'ecrit dans le `note` du panneau voisin.
    if kind == "image":
        img = _image(block.get("src"), "bande")
        if not img:
            return ""
        hauteur = block.get("height")
        style = f' style="max-height:{int(hauteur)}px"' if hauteur else ""
        return f'<div class="bande-hote"{style}>{img}</div>'
    if kind == "panel":
        accent = esc(block.get("accent", "neutral"))
        head = (
            f'<div class="panel-head {accent}">{_prop(block.get("prop"))}'
            f'<span>{esc(block["title"])}</span></div>'
        ) if block.get("title") else ""
        body = "".join(render_item(i) for i in block.get("items", []))
        # `illus` pose l'illustration A COTE du texte et non dedans: une image intercalee
        # entre deux cartes casse la lecture verticale, alors qu'a cote elle accompagne.
        # C'est la disposition que la generation choisit d'elle-meme quand on la laisse
        # faire, et elle a raison.
        illus = _image(block.get("illus"), "illus")
        corps = f'<div class="panel-body">{body}</div>'
        if illus:
            corps = f'<div class="panel-avec-illus">{illus}{corps}</div>'
        # `bg` reste un FILIGRANE, jamais un fond franc: l'opacite vit dans le theme, donc
        # un theme sombre peut la revoir sans que le YAML bouge. Une image de fond lisible
        # rendrait le texte illisible, ce qui est l'inverse du service rendu.
        fond = _image(block.get("bg"), "fond")
        return f'<div class="panel {accent}">{fond}{head}{corps}</div>'
    raise SystemExit(f"bloc inconnu: {kind!r}")


def build_html(spec: dict, css: str, js: str = "") -> str:
    blocks = "".join(render_block(b) for b in spec.get("blocks", []))
    title = f'<h1>{esc(spec["title"])}</h1>' if spec.get("title") else ""
    banner = f'<div class="banner">{esc(spec["banner"])}</div>' if spec.get("banner") else ""
    width = int(spec.get("width", 1536))
    return (
        "<!doctype html><html><head><meta charset='utf-8'><style>\n"
        f":root {{ --w: {width}px; }}\n{css}\n</style></head>"
        f"<body><div class='sheet'>{title}{blocks}{banner}</div>{js}</body></html>"
    )


def _trim(path: pathlib.Path, pad: int = 28) -> None:
    """Rogne la bande de fond sous le contenu, en gardant une marge.

    Le fond n'est PAS suppose uni. La premiere version comparait chaque ligne a la couleur
    du pixel en haut a gauche, ce qui a echoue des le second theme : `blueprint` a un fond
    quadrille, donc aucune ligne n'est d'une seule couleur, et l'image est sortie a 4000
    pixels de haut avec les trois quarts vides.

    A la place, on lit la PALETTE du bas de l'image, qui est forcement du fond puisque le
    contenu s'arrete plus haut, puis on remonte jusqu'a la premiere ligne qui contient une
    couleur etrangere a cette palette. Un motif periodique passe, un degrade aussi.

    Si cette palette est anormalement riche, c'est que le contenu descend jusqu'en bas :
    on ne rogne rien plutot que de couper au hasard.
    """
    try:
        from PIL import Image
    except ImportError:  # le rognage est un confort, pas une dependance dure
        return
    with Image.open(path) as im:
        im = im.convert("RGB")
        largeur, hauteur = im.size
        bande = max(48, hauteur // 20)
        echantillon = im.crop((0, hauteur - bande, largeur, hauteur))
        couleurs = echantillon.getcolors(largeur * bande)
        if couleurs is None or len(couleurs) > 64:
            return
        fond = {c for _, c in couleurs}
        bas = hauteur
        while bas > 1:
            ligne = im.crop((0, bas - 1, largeur, bas)).getcolors(largeur + 1) or []
            if any(c not in fond for _, c in ligne):
                break
            bas -= 1
        if bas >= hauteur - 1:
            return
        im.crop((0, 0, largeur, min(hauteur, bas + pad))).save(path)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("spec")
    ap.add_argument("--theme", default="notebook")
    ap.add_argument("--out", required=True)
    ap.add_argument("--keep-html", help="ecrire aussi le HTML intermediaire, pour le mettre au point")
    args = ap.parse_args()

    spec = yaml.safe_load(pathlib.Path(args.spec).read_text(encoding="utf-8"))
    theme = THEMES / f"{args.theme}.css"
    if not theme.is_file():
        dispo = ", ".join(sorted(p.stem for p in THEMES.glob("*.css"))) or "(aucun)"
        sys.exit(f"theme inconnu: {args.theme}. Disponibles: {dispo}")

    # Un theme peut embarquer un script, pour ce que le CSS ne sait pas faire : un trait
    # croque, par exemple. Il tourne APRES la mise en page, donc il lit des positions deja
    # calculees et n'a pas a les recalculer.
    script = THEMES / f"{args.theme}.js"
    js = ""
    if script.is_file():
        rough = ASSETS / "rough.js"
        socle = f"<script>{rough.read_text(encoding='utf-8')}</script>" if rough.is_file() else ""
        js = socle + f"<script>{script.read_text(encoding='utf-8')}</script>"
    page = build_html(spec, theme.read_text(encoding="utf-8"), js)
    if args.keep_html:
        pathlib.Path(args.keep_html).write_text(page, encoding="utf-8")

    out = pathlib.Path(args.out).resolve()
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        src = pathlib.Path(tmp) / "page.html"
        src.write_text(page, encoding="utf-8")
        width = int(spec.get("width", 1536))
        # Hauteur genereuse puis rognage : deviner la hauteur coupe le bas des que le
        # contenu grandit d'une ligne, ce qui est arrive au premier rendu. Le rognage la
        # rend exacte quel que soit le contenu, et supprime aussi le vide en bas.
        cmd = [
            "chromium", "--headless", "--disable-gpu", "--no-sandbox", "--hide-scrollbars",
            f"--window-size={width},{int(spec.get('max_height', 4000))}",
            f"--screenshot={out}", f"file://{src}",
        ]
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
    if not out.is_file() or out.stat().st_size == 0:
        sys.exit(f"chromium n'a rien produit: {(proc.stderr or proc.stdout)[:500]}")
    _trim(out)
    print(out)


if __name__ == "__main__":
    main()
