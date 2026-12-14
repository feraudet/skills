// Rendu des fichiers OpenSpec, vue interne seulement. Injecté dans la fonction de la page, après commun.js.
// Chaque rendu passe par DOMPurify. Sans marked ou DOMPurify (CDN injoignable), le texte brut s'affiche échappé.

// Chemin du repo visé par un lien relatif écrit dans le fichier `depuis` ; null s'il sort du repo.
function cheminRelatif(depuis, cible) {
  const i = cible.indexOf('#');
  const ancre = i >= 0 ? cible.slice(i + 1) : '';
  const chemin = (i >= 0 ? cible.slice(0, i) : cible).split('?')[0];
  const parts = chemin.startsWith('/') ? [] : depuis.split('/').slice(0, -1);
  for (const morceau of chemin.split('/')) {
    let p;
    try { p = decodeURIComponent(morceau); } catch (e) { p = morceau; }
    if (p === '' || p === '.') continue;
    if (p === '..') { if (!parts.length) return null; parts.pop(); } else parts.push(p);
  }
  return parts.length ? { chemin: parts.join('/'), ancre } : null;
}

// Un lien http(s) reste tel quel ; un lien relatif va vers le fichier sur la forge ; tout autre schéma
// (javascript:, data:, mailto:, //hôte) est retiré.
function cibleRelative(href, depuis, vers, avecAncre) {
  if (href == null) return null;
  const h = String(href).trim();
  if (urlSure(h)) return h;
  const net = h.replace(/[\s\u0000-\u001f\u007f]/g, '');
  if (!net || /^[a-z][a-z0-9+.-]*:/i.test(net) || /^[\\/]{2}/.test(net)) return null;
  if (net.startsWith('#')) { const base = avecAncre && vers(depuis); return base ? base + net : null; }
  const r = cheminRelatif(depuis, h);
  const base = r && vers(r.chemin);
  return base ? base + (avecAncre && r.ancre ? '#' + r.ancre : '') : null;
}
const cibleLien = (href, depuis, versFichier) => cibleRelative(href, depuis, versFichier, true);
// Image relative : fichier brut sur la forge (`/raw/<branche>/…`). Sans forge, ou hors du repo : retirée.
const cibleImage = (src, depuis, versBrut) => cibleRelative(src, depuis, versBrut, false);

const MD_PURIFY = { USE_PROFILES: { html: true }, FORBID_TAGS: ['style', 'form', 'button', 'textarea', 'select'],
                    FORBID_ATTR: ['style'] };

function rendreMd(texte, depuis, versFichier, versBrut, libs = globalThis) {
  const M = libs && libs.marked, P = libs && libs.DOMPurify;
  const brut = `<pre class="md-brut">${esc(texte)}</pre>`;
  if (!M || typeof M.parse !== 'function' || !P || typeof P.sanitize !== 'function') return brut;
  const reecrire = n => {
    if (typeof n.hasAttribute !== 'function') return;  // nœud texte
    if (n.hasAttribute('href')) {
      const c = n.tagName === 'A' ? cibleLien(n.getAttribute('href'), depuis, versFichier) : null;
      if (c) {
        n.setAttribute('href', c); n.setAttribute('target', '_blank'); n.setAttribute('rel', 'noopener noreferrer');
      } else {
        n.removeAttribute('href'); n.removeAttribute('target'); n.removeAttribute('rel');
      }
    }
    if (n.tagName === 'IMG') {
      n.removeAttribute('srcset');
      const c = cibleImage(n.getAttribute('src'), depuis, versBrut);
      if (c) { n.setAttribute('src', c); n.setAttribute('loading', 'lazy'); n.setAttribute('referrerpolicy', 'no-referrer'); }
      else n.removeAttribute('src');  // masquée par le CSS (img:not([src]))
    }
    if (n.tagName === 'INPUT') n.setAttribute('disabled', '');  // cases de tasks.md : lecture seule
  };
  P.addHook('afterSanitizeAttributes', reecrire);
  try {
    return P.sanitize(M.parse(String(texte), { gfm: true, async: false }), MD_PURIFY);
  } catch (e) {
    return brut;
  } finally {
    P.removeHook('afterSanitizeAttributes', reecrire);
  }
}

function tailleLisible(octets) {
  if (octets < 1024) return `${octets} o`;
  if (octets < 1024 * 1024) return `${Math.round(octets / 1024)} ko`;
  return `${(octets / 1048576).toFixed(1).replace(/\.0$/, '').replace('.', ',')} Mo`;
}
