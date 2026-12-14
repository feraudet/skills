#!/usr/bin/env python3
"""Construit et ouvre la galerie des chartes: une vignette par charte, rangée par famille.

Pourquoi une page et pas une liste: une charte se choisit a l'oeil. « papier creme, pastels »
ne dit pas grand-chose ; l'apercu du meme contenu rendu dans chaque charte se compare d'un coup.
Et Claude Code n'affiche pas d'image dans le terminal, donc la page s'ouvre dans le navigateur.

Sources, rien d'autre:
  chartes/*.txt          les chartes elles-memes, toutes affichees
  chartes/README.md      les familles (sections ##) et la description de chaque charte
  chartes/apercus/*.jpg  l'apercu de chaque charte, meme contenu pour toutes

Une charte absente du README tombe dans « Non classées », une charte sans apercu garde sa
case avec la mention « pas d'aperçu »: ce qui manque se voit au lieu de disparaitre.

usage: galerie.py [--no-open] [--out FICHIER]
"""
import argparse
import os
import html
import re
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
CHARTES = RACINE / "chartes"
APERCUS = CHARTES / "apercus"

PREFIXE = "apercus"  # chemin des apercus vu depuis la page, recalcule dans main()
LIGNE = re.compile(r"^\|\s*`([^`]+)\.txt`\s*\|(.*)\|(.*)\|\s*$")


def lire_familles():
    """Rend [(titre, [(nom, aspect, usage), ...]), ...] dans l'ordre du README."""
    familles, courante = [], None
    readme = CHARTES / "README.md"
    if not readme.exists():
        return familles
    for ligne in readme.read_text(encoding="utf-8").splitlines():
        if ligne.startswith("## "):
            courante = (ligne[3:].strip(), [])
            familles.append(courante)
            continue
        m = LIGNE.match(ligne)
        if m and courante is not None:
            courante[1].append((m.group(1), m.group(2).strip(), m.group(3).strip()))
    return [f for f in familles if f[1]]


def md(texte):
    """Le seul markdown des tableaux: le gras et le code."""
    t = html.escape(texte)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    return re.sub(r"`(.+?)`", r"<code>\1</code>", t)


def carte(nom, aspect, usage):
    img = APERCUS / f"{nom}.jpg"
    if img.exists():
        visuel = (f'<button class="apercu" data-src="{PREFIXE}/{nom}.jpg" aria-label="Agrandir {nom}">'
                  f'<img src="{PREFIXE}/{nom}.jpg" alt="Aperçu de la charte {nom}" loading="lazy"></button>')
    else:
        visuel = '<div class="apercu vide">pas d\'aperçu</div>'
    cherche = html.escape(f"{nom} {aspect} {usage}".lower())
    return f"""<article class="carte" data-cherche="{cherche}">
  {visuel}
  <div class="corps">
    <div class="tete"><h3>{html.escape(nom)}</h3>
      <button class="copier" data-nom="{html.escape(nom)}">copier le nom</button></div>
    <p class="aspect">{md(aspect)}</p>
    <p class="usage">{md(usage)}</p>
  </div>
</article>"""


def construire():
    presentes = sorted(p.stem for p in CHARTES.glob("*.txt"))
    familles = lire_familles()
    classees = {n for _, lignes in familles for n, _, _ in lignes}
    # Une ligne du README qui nomme une charte disparue ne doit pas faire une case fantome.
    familles = [(t, [l for l in lignes if l[0] in presentes]) for t, lignes in familles]
    orphelines = [n for n in presentes if n not in classees]
    if orphelines:
        familles.append(("Non classées", [(n, "absente du README", "") for n in orphelines]))

    sections = []
    for titre, lignes in familles:
        if not lignes:
            continue
        cartes = "\n".join(carte(*l) for l in lignes)
        sections.append(f'<section><h2>{md(titre)} <span class="nb">{len(lignes)}</span></h2>'
                        f'<div class="grille">{cartes}</div></section>')
    sans = sum(1 for n in presentes if not (APERCUS / f"{n}.jpg").exists())
    return PAGE.format(nombre=len(presentes), sans=sans, sections="\n".join(sections))


PAGE = """<!doctype html>
<html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Chartes infographie</title>
<style>
:root {{ --fond:#F6F6F4; --carte:#FFFFFF; --texte:#1D1D1F; --doux:#6E6E73; --filet:#E3E3E0;
        --accent:#2F5BEA; --ok:#1F8A4C; }}
@media (prefers-color-scheme: dark) {{
  :root {{ --fond:#161618; --carte:#232326; --texte:#F2F2F4; --doux:#A1A1A6; --filet:#34343A;
          --accent:#7C9BFF; --ok:#4CC27E; }} }}
* {{ box-sizing:border-box; }}
body {{ margin:0; background:var(--fond); color:var(--texte);
       font:15px/1.45 -apple-system, BlinkMacSystemFont, "Helvetica Neue", sans-serif; }}
header {{ position:sticky; top:0; z-index:2; background:var(--fond); border-bottom:1px solid var(--filet);
         padding:14px 24px; display:flex; gap:16px; align-items:center; flex-wrap:wrap; }}
header h1 {{ font-size:18px; margin:0; }}
header .info {{ color:var(--doux); font-size:13px; }}
header input {{ margin-left:auto; min-width:240px; padding:7px 10px; border-radius:8px;
               border:1px solid var(--filet); background:var(--carte); color:var(--texte); font:inherit; }}
main {{ padding:8px 24px 48px; max-width:1500px; margin:0 auto; }}
h2 {{ font-size:16px; margin:28px 0 12px; }}
h2 .nb {{ color:var(--doux); font-weight:400; }}
.grille {{ display:grid; grid-template-columns:repeat(auto-fill, minmax(330px, 1fr)); gap:16px; }}
.carte {{ background:var(--carte); border:1px solid var(--filet); border-radius:12px; overflow:hidden;
         display:flex; flex-direction:column; }}
.apercu {{ display:block; width:100%; aspect-ratio:1376/768; border:0; padding:0; margin:0;
          background:var(--filet); cursor:zoom-in; }}
.apercu img {{ width:100%; height:100%; object-fit:cover; display:block; }}
.apercu.vide {{ display:flex; align-items:center; justify-content:center; color:var(--doux);
               cursor:default; font-size:13px; }}
.corps {{ padding:10px 14px 14px; }}
.tete {{ display:flex; align-items:center; justify-content:space-between; gap:8px; }}
.tete h3 {{ margin:0; font-size:15px; font-family:ui-monospace, Menlo, monospace; }}
.copier {{ border:1px solid var(--filet); background:transparent; color:var(--accent); border-radius:6px;
          padding:3px 8px; font:12px/1.4 inherit; cursor:pointer; }}
.copier.fait {{ color:var(--ok); border-color:var(--ok); }}
.aspect {{ margin:6px 0 2px; }}
.usage {{ margin:0; color:var(--doux); font-size:13px; }}
code {{ font-size:12px; }}
.cache {{ display:none; }}
#zoom {{ position:fixed; inset:0; background:rgba(0,0,0,.85); display:none; align-items:center;
        justify-content:center; z-index:9; cursor:zoom-out; padding:24px; }}
#zoom img {{ max-width:100%; max-height:100%; border-radius:6px; }}
#zoom.ouvert {{ display:flex; }}
@media (max-width:600px) {{ header, main {{ padding-left:16px; padding-right:16px; }}
  header input {{ margin-left:0; width:100%; min-width:0; }} .grille {{ grid-template-columns:1fr; }} }}
</style></head>
<body>
<header>
  <h1>Chartes infographie</h1>
  <span class="info">{nombre} chartes, {sans} sans aperçu. Même contenu partout, pour comparer.</span>
  <input id="filtre" type="search" placeholder="filtrer : sombre, atelier, papier…" autofocus>
</header>
<main>
{sections}
</main>
<div id="zoom"><img alt=""></div>
<script>
const zoom = document.getElementById('zoom');
document.querySelectorAll('button.apercu').forEach(b => b.addEventListener('click', () => {{
  zoom.querySelector('img').src = b.dataset.src; zoom.classList.add('ouvert'); }}));
zoom.addEventListener('click', () => zoom.classList.remove('ouvert'));
document.addEventListener('keydown', e => {{ if (e.key === 'Escape') zoom.classList.remove('ouvert'); }});

function copier(txt) {{
  if (navigator.clipboard && window.isSecureContext) return navigator.clipboard.writeText(txt);
  const t = document.createElement('textarea'); t.value = txt; document.body.appendChild(t);
  t.select(); document.execCommand('copy'); t.remove(); return Promise.resolve();
}}
document.querySelectorAll('.copier').forEach(b => b.addEventListener('click', () => {{
  copier(b.dataset.nom).then(() => {{ b.textContent = 'copié'; b.classList.add('fait');
    setTimeout(() => {{ b.textContent = 'copier le nom'; b.classList.remove('fait'); }}, 1500); }});
}}));

document.getElementById('filtre').addEventListener('input', e => {{
  const q = e.target.value.trim().toLowerCase();
  document.querySelectorAll('.carte').forEach(c =>
    c.classList.toggle('cache', q !== '' && !c.dataset.cherche.includes(q)));
  document.querySelectorAll('section').forEach(s =>
    s.classList.toggle('cache', !s.querySelector('.carte:not(.cache)')));
}});
</script>
</body></html>
"""


def main():
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--no-open", action="store_true", help="construit la page sans l'ouvrir")
    p.add_argument("--out", type=Path, default=CHARTES / "galerie.html",
                   help="fichier de sortie, chartes/galerie.html par defaut")
    a = p.parse_args()
    global PREFIXE
    PREFIXE = os.path.relpath(APERCUS, a.out.resolve().parent)
    a.out.write_text(construire(), encoding="utf-8")
    print(a.out)
    if not a.no_open:
        subprocess.run(["open", str(a.out)], check=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
