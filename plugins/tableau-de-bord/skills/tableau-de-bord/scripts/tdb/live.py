"""Lot de documents de l'Artifact live (type Dashboard de claude.ai).

La page ne contient aucun chiffre : chaque carte affiche `-` jusqu'à ce que `dash.onData`
apporte la réponse de la source. Les valeurs sont écrites avec `textContent`, jamais `innerHTML`.
"""
import json
from html import escape

# JS de la page. `liveLignes` est une fonction pure (testée sous node) :
# - un tableau reste tel quel ;
# - un objet avec `rows`, `data` ou `results` (tableau) donne ce tableau ;
# - tout autre objet donne une seule ligne, aplatie sur un niveau (clés pointées) ;
# - un scalaire donne [{valeur: x}] ; null ou undefined donne [].
SCRIPT = r"""
function liveLignes(reponse) {
  if (reponse === null || reponse === undefined) return [];
  if (Array.isArray(reponse)) return reponse;
  if (typeof reponse !== 'object') return [{valeur: reponse}];
  var cles = ['rows', 'data', 'results'];
  for (var i = 0; i < cles.length; i++) {
    if (Array.isArray(reponse[cles[i]])) return reponse[cles[i]];
  }
  var ligne = {};
  Object.keys(reponse).forEach(function (k) {
    var v = reponse[k];
    if (v !== null && typeof v === 'object' && !Array.isArray(v)) {
      Object.keys(v).forEach(function (s) { ligne[k + '.' + s] = v[s]; });
    } else {
      ligne[k] = v;
    }
  });
  return [ligne];
}
// fin liveLignes

function liveFormat(valeur, format) {
  if (valeur === null || valeur === undefined || valeur === '') return '-';
  if (format === 'euros' || format === 'nombre') {
    var n = Number(valeur);
    if (!isFinite(n)) return String(valeur);
    if (format === 'euros') return new Intl.NumberFormat('fr-FR', {style: 'currency', currency: 'EUR'}).format(n);
    return new Intl.NumberFormat('fr-FR').format(n);
  }
  if (format === 'date') {
    var d = new Date(valeur);
    return isNaN(d.getTime()) ? String(valeur) : d.toLocaleDateString('fr-FR');
  }
  return String(valeur);
}

function liveValeur(carte) {
  var etat = dash.data(carte.dataset.source);
  if (!etat || etat.status !== 'ok') return '-';
  var lignes = liveLignes(etat.data);
  if (carte.dataset.field) {
    var ligne = lignes[Number(carte.dataset.row || 0)];
    return ligne ? liveFormat(ligne[carte.dataset.field], carte.dataset.format) : '-';
  }
  return liveFormat(lignes.length, carte.dataset.format);
}

dash.onData(function () {
  document.querySelectorAll('.live-carte').forEach(function (carte) {
    carte.querySelector('.live-valeur').textContent = liveValeur(carte);
  });
});
"""

STYLE = """
.live-page { font-family: var(--font-anthropic-sans); color: var(--color-fg); padding: 16px; }
.live-page h1 { font-family: var(--font-anthropic-serif); font-size: 1.5rem; margin: 0 0 16px; }
.live-grille { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 12px; }
.live-carte { background: var(--color-panel); border: 1px solid var(--color-border-line); border-radius: 8px; padding: 16px; }
.live-titre { color: var(--color-fg-muted); font-size: 0.85rem; margin-bottom: 8px; }
.live-valeur { font-family: var(--font-anthropic-serif); font-size: 2rem; color: var(--color-fg); }
@media (max-width: 400px) { .live-grille { grid-template-columns: 1fr; } }
"""


def _carte(ind: dict) -> str:
    marques = f'data-source="{escape(ind["source"])}"'
    if ind.get("champ"):
        marques += f' data-field="{escape(ind["champ"])}" data-row="0"'
    marques += f' data-format="{escape(ind["format"])}"'
    return (f'<div class="live-carte" {marques}><div class="live-titre">{escape(ind["titre"])}</div>'
            f'<div class="live-valeur">-</div></div>')


def page_live(live: dict) -> str:
    """Le HTML de `files/index.html` : un titre, une grille de cartes, un seul script."""
    cartes = "\n".join(_carte(i) for i in live["indicateurs"])
    script = SCRIPT.replace("</", "<\\/")
    return (f"<style>{STYLE}</style>\n"
            f'<div class="live-page"><h1>{escape(live["titre"])}</h1>\n'
            f'<div class="live-grille">\n{cartes}\n</div></div>\n'
            f"<script>{script}</script>\n")


MAX_ECRITURES = 50  # limite d'un `ArtifactData batch`


def lot_live(live: dict, maintenant: str, versions: dict[str, int] | None = None) -> list[dict]:
    """Les écritures pour `ArtifactData batch`, dans l'ordre : meta, datasets, index.html, puis
    les suppressions. `versions` associe `collection/doc_id` à la version lue dans le store : le
    store exige `if_version` pour écrire un document qui existe déjà. Un dataset du store qui n'est
    plus dans le yaml est supprimé, pour que sa source cesse de tourner."""
    versions = versions or {}

    def doc(op: str, collection: str, doc_id: str, data: dict) -> dict:
        entree = {"op": op, "collection": collection, "doc_id": doc_id, "data": data}
        if f"{collection}/{doc_id}" in versions:
            entree["if_version"] = versions[f"{collection}/{doc_id}"]
        return entree

    lot = [doc("set", "dash", "meta", {"title": live["titre"]})]
    for s in live["sources"]:
        lot.append(doc("set", "datasets", s["id"], {
            "title": s["titre"], "description": s["description"],
            "source": {"kind": "query", "connector": s["connecteur"], "tool": s["outil"], "args": s["args"]}}))
    lot.append(doc("set", "files", "index.html", {"text": page_live(live)}))
    gardes = {s["id"] for s in live["sources"]}
    for cle, version in versions.items():
        collection, _, doc_id = cle.partition("/")
        if collection == "datasets" and doc_id not in gardes:
            lot.append({"op": "delete", "collection": "datasets", "doc_id": doc_id, "if_version": version})
    if len(lot) > MAX_ECRITURES:
        raise ValueError(f"Le lot compte {len(lot)} écritures, la limite d'un batch est {MAX_ECRITURES} : "
                         f"réduire le nombre de sources")
    return lot
