// Fonctions communes aux deux pages. Injecté dans la fonction de chaque page, juste après la lecture de D.
const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const dfr = s => { if (!s) return '-'; const [y, m, d] = String(s).slice(0, 10).split('-'); return esc(d ? `${d}/${m}/${y}` : s); };
// Seuls les liens http(s) deviennent des href : ni `javascript:`, ni `data:`.
const urlSure = u => typeof u === 'string' && /^https?:\/\//i.test(u) ? u : null;
const chip = (cls, txt) => `<span class="chip ${cls}">${esc(txt)}</span>`;
const ETAT = { 'livrée': 'ok', 'en cours': 'info', 'plan': 'warn', 'spec': 'mute', 'archivée': 'mute' };
const pct = s => s.nb ? Math.round(s.faites / s.nb * 100) : (s.etat === 'livrée' ? 100 : 0);
// Couleurs des domaines : calculées par generer.py, seulement pour les domaines de la page.
const couleur = nom => (D.couleurs || {})[nom] || 'var(--accent)';

const sections = [];
const add = (id, num, titre, corps) => sections.push(`<section class="card" id="${id}"><h2><span class="num">${num}</span>${esc(titre)}</h2>${corps}</section>`);
const vide = txt => `<p class="vide">${esc(txt)}</p>`;

// Boutons du filtre : « Tous », puis un bouton par domaine, du plus fourni au moins fourni.
const PAGE = 25;
function filtresDuFil(fil) {
  const compte = {};
  for (const a of fil) compte[a.domaine] = (compte[a.domaine] || 0) + 1;
  const domaines = Object.keys(compte).sort((x, y) => compte[y] - compte[x] || x.localeCompare(y, 'fr'));
  return `<div class="filtres" role="group" aria-label="Filtrer par domaine">
      <button type="button" class="tous" data-dom="" aria-pressed="true">Tous <span class="n">${fil.length}</span></button>
      ${domaines.map(d => `<button type="button" style="--dom:${couleur(d)}" data-dom="${esc(d)}" aria-pressed="false">${esc(d)} <span class="n">${compte[d]}</span></button>`).join('')}
    </div>`;
}

// Filtre du fil par domaine : 25 lignes, puis « Voir les N plus anciennes ».
function brancherFiltre() {
  function filtrer(dom, tout) {
    const ul = document.querySelector('ul.fil'), plus = document.querySelector('.fil-plus');
    if (!ul) return;
    let nb = 0;
    for (const li of ul.children) {
      const ok = !dom || li.dataset.dom === dom;
      if (ok) nb++;
      li.hidden = !ok || (!tout && nb > PAGE);
    }
    plus.hidden = tout || nb <= PAGE;
    if (!plus.hidden) plus.textContent = `Voir les ${nb - PAGE} plus anciennes`;
    plus.onclick = () => filtrer(dom, true);
  }
  document.querySelectorAll('.filtres button').forEach(b => b.addEventListener('click', () => {
    document.querySelectorAll('.filtres button').forEach(x => x.setAttribute('aria-pressed', String(x === b)));
    filtrer(b.dataset.dom, false);
  }));
  filtrer('', false);
}

// Section à mettre en évidence dans la barre : la première visible dans l'ordre de la page,
// sinon celle d'avant (entre deux sections, rien ne clignote).
function sectionActive(ordre, visibles, precedente) {
  return ordre.find(id => visibles.has(id)) || precedente;
}

// Barre de sections : ombre une fois collée, section visible surlignée, ancres sous la barre.
function brancherNavigation() {
  const nav = document.querySelector('nav.toc'), head = document.querySelector('.head');
  if (!nav || !('IntersectionObserver' in window)) return;
  const liens = [...nav.querySelectorAll('a[href^="#"]')];
  const ordre = liens.map(a => a.getAttribute('href').slice(1)).filter(id => document.getElementById(id));
  const hauteur = () => document.documentElement.style.setProperty('--toc-h', nav.offsetHeight + 'px');
  hauteur();
  window.addEventListener('resize', hauteur);

  // Collée dès que l'en-tête est sorti de l'écran.
  if (head) new IntersectionObserver(([e]) => nav.classList.toggle('colle', !e.isIntersecting)).observe(head);

  const visibles = new Set();
  let active = null;
  const marquer = () => {
    const id = sectionActive(ordre, visibles, active);
    if (id === active) return;
    active = id;
    for (const a of liens) {
      const ok = a.getAttribute('href') === '#' + id;
      if (ok) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current');
      // Sur mobile, la barre défile seule pour garder le lien actif en vue (jamais la page).
      if (ok && nav.scrollWidth > nav.clientWidth) {
        const g = a.offsetLeft - nav.offsetLeft, d = g + a.offsetWidth;
        if (g < nav.scrollLeft || d > nav.scrollLeft + nav.clientWidth) nav.scrollLeft = Math.max(0, g - 16);
      }
    }
  };
  const obs = new IntersectionObserver(entrees => {
    for (const e of entrees) (e.isIntersecting ? visibles.add(e.target.id) : visibles.delete(e.target.id));
    marquer();
  }, { rootMargin: `-${nav.offsetHeight + 1}px 0px -55% 0px` });
  ordre.forEach(id => obs.observe(document.getElementById(id)));
}
