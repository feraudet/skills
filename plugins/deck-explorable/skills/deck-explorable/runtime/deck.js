/* Navigation du deck explorable : fil, détails, fil d'Ariane, plan, adresse, plein écran. */
(function () {
  "use strict";

  var data = JSON.parse(document.getElementById("deck-data").textContent);
  var fil = data.fil;
  var pages = data.pages;
  var canevas = document.querySelector(".canevas");
  var scene = document.querySelector(".scene");
  var ariane = document.querySelector(".ariane");
  var position = document.querySelector(".position");
  var planEl = document.querySelector(".plan");
  var planCorps = document.querySelector(".plan-corps");
  var boutonRetour = document.querySelector('[data-action="retour"]');

  var courante = null;   // page affichée
  var depuis = fil[0];   // page du fil d'où on est parti vers un détail
  var chemin = [];       // le chemin réellement suivi depuis la page du fil
  var vues = lireVues();

  function lireVues() {
    try {
      return JSON.parse(sessionStorage.getItem("deck-vues") || "{}") || {};
    } catch (e) {
      return {};
    }
  }

  function noterVue(id) {
    vues[id] = true;
    try {
      sessionStorage.setItem("deck-vues", JSON.stringify(vues));
    } catch (e) { /* stockage indisponible : on garde la mémoire de l'onglet */ }
  }

  function dansLeFil(id) { return fil.indexOf(id) !== -1; }

  function existe(id) { return Object.prototype.hasOwnProperty.call(pages, id); }

  // Les pages qui mènent à id par un lien.
  function entrees(id) {
    return Object.keys(pages).filter(function (p) { return p !== id && (pages[p].liens || []).indexOf(id) !== -1; });
  }

  function suivreChemin(id) {
    var i = chemin.indexOf(id);
    if (dansLeFil(id)) { chemin = [id]; }
    else if (i !== -1) { chemin = chemin.slice(0, i + 1); }
    else if (courante !== null && existe(courante) && (pages[courante].liens || []).indexOf(id) !== -1) { chemin = chemin.concat([id]); }
    else { chemin = chaine(id); }
  }

  function chaine(id) {
    var out = [];
    var seen = {};
    while (id && pages[id] && !seen[id]) {
      seen[id] = true;
      out.unshift(id);
      id = pages[id].parent;
    }
    return out;
  }

  function racine(id) { return chaine(id)[0]; }

  function afficher(id) {
    if (!pages[id]) { id = fil[0]; }
    var tpl = document.querySelector('template[data-page="' + id + '"]');
    if (!tpl) { return; }
    canevas.textContent = "";
    canevas.appendChild(tpl.content.cloneNode(true));
    window.scrollTo(0, 0);
    suivreChemin(id);
    if (dansLeFil(id)) { depuis = id; }
    else if (dansLeFil(chemin[0])) { depuis = chemin[0]; }
    else if (courante === null) { depuis = racine(id) || depuis; }
    courante = id;
    noterVue(id);
    document.title = pages[id].titre + " · " + data.titre;
    dessinerAriane();
    dessinerPosition();
    boutonRetour.hidden = dansLeFil(id);
    mettreAEchelle();
    if (!planEl.hidden) { dessinerPlan(); }
  }

  function lien(id, texte) {
    var a = document.createElement("a");
    a.href = "#" + id;
    a.textContent = texte;
    return a;
  }

  function dessinerAriane() {
    ariane.textContent = "";
    var ids = chemin.length ? chemin : chaine(courante);
    ids.forEach(function (id, i) {
      if (i > 0) {
        var sep = document.createElement("span");
        sep.className = "sep";
        sep.textContent = "›";
        ariane.appendChild(sep);
      }
      var a = lien(id, pages[id].titre);
      if (id === courante) { a.setAttribute("aria-current", "page"); }
      ariane.appendChild(a);
    });
    var avant = ids.length > 1 ? ids[ids.length - 2] : null;
    var autres = dansLeFil(courante) ? [] : entrees(courante).filter(function (p) { return p !== avant; });
    if (autres.length) {
      var brins = document.createElement("span");
      brins.className = "brins";
      brins.appendChild(document.createTextNode("Aussi depuis : "));
      autres.forEach(function (p, i) {
        if (i > 0) { brins.appendChild(document.createTextNode(" · ")); }
        brins.appendChild(lien(p, pages[p].titre));
      });
      ariane.appendChild(brins);
    }
  }

  function dessinerPosition() {
    var i = fil.indexOf(courante);
    position.textContent = i !== -1 ? (i + 1) + " / " + fil.length : "détail · " + (fil.indexOf(depuis) + 1) + " / " + fil.length;
  }

  function aller(id) {
    if (!pages[id]) { id = fil[0]; }
    if (location.hash.slice(1) === id) { afficher(id); return; }
    location.hash = id;
  }

  function suivant() {
    var i = fil.indexOf(dansLeFil(courante) ? courante : depuis);
    if (i < fil.length - 1) { aller(fil[i + 1]); }
  }

  function precedent() {
    if (!dansLeFil(courante)) { retour(); return; }
    var i = fil.indexOf(courante);
    if (i > 0) { aller(fil[i - 1]); }
  }

  function retour() {
    if (dansLeFil(courante)) { return; }
    if (chemin.length > 1) { aller(chemin[chemin.length - 2]); return; }
    var parent = pages[courante].parent;
    aller(parent && existe(parent) ? parent : depuis);
  }

  function enfants(id) {
    return Object.keys(pages).filter(function (p) { return pages[p].parent === id && !dansLeFil(p); });
  }

  function arbre(id) {
    var li = document.createElement("li");
    var a = lien(id, pages[id].titre);
    if (vues[id]) { a.className = "vue"; }
    if (id === courante) { a.setAttribute("aria-current", "page"); }
    li.appendChild(a);
    var sous = enfants(id);
    if (sous.length) {
      var ul = document.createElement("ul");
      sous.forEach(function (s) { ul.appendChild(arbre(s)); });
      li.appendChild(ul);
    }
    return li;
  }

  function dessinerPlan() {
    planCorps.textContent = "";
    var sections = data.sections.length ? data.sections : [{ titre: data.titre, debut: fil[0] }];
    var debuts = sections.map(function (s) { return fil.indexOf(s.debut); });
    sections.forEach(function (s, n) {
      var bloc = document.createElement("div");
      bloc.className = "plan-section";
      var h = document.createElement("h3");
      h.textContent = s.titre;
      bloc.appendChild(h);
      var ul = document.createElement("ul");
      var fin = n + 1 < debuts.length ? debuts[n + 1] : fil.length;
      fil.slice(debuts[n], fin).forEach(function (id) { ul.appendChild(arbre(id)); });
      bloc.appendChild(ul);
      planCorps.appendChild(bloc);
    });
  }

  function plan(ouvert) {
    planEl.hidden = !ouvert;
    if (ouvert) {
      dessinerPlan();
      var actif = planEl.querySelector('[aria-current="page"]');
      if (actif) { actif.focus(); }
    }
  }

  function pleinEcran() {
    if (document.fullscreenElement) { document.exitFullscreen(); return; }
    if (document.documentElement.requestFullscreen) { document.documentElement.requestFullscreen(); }
  }

  // Une page plus haute que le canevas est réduite pour tenir entière, jamais coupée en bas.
  function ajusterHauteur() {
    var page = canevas.querySelector(".page");
    canevas.style.height = "";
    if (!page || window.matchMedia("(max-width: 700px)").matches) { return 1080; }
    page.style.height = "auto";
    page.style.minHeight = "1080px";
    var hauteur = Math.max(1080, page.scrollHeight);
    page.style.height = hauteur + "px";
    canevas.style.height = hauteur + "px";
    return hauteur;
  }

  function mettreAEchelle() {
    var hauteur = ajusterHauteur();
    if (window.matchMedia("(max-width: 700px)").matches) { canevas.style.transform = ""; return; }
    var s = Math.min(scene.clientWidth / 1920, scene.clientHeight / hauteur);
    canevas.style.transform = "translate(-50%, -50%) scale(" + s + ")";
  }

  document.addEventListener("click", function (e) {
    var action = e.target.closest("[data-action]");
    if (action) {
      var nom = action.getAttribute("data-action");
      if (nom === "retour") { retour(); }
      if (nom === "precedent") { precedent(); }
      if (nom === "suivant") { suivant(); }
      if (nom === "plan") { plan(true); }
      if (nom === "fermer-plan") { plan(false); }
      if (nom === "plein-ecran") { pleinEcran(); }
      return;
    }
    var vers = e.target.closest("[data-vers]");
    if (vers && canevas.contains(vers)) { e.preventDefault(); aller(vers.getAttribute("data-vers")); return; }
    var a = e.target.closest('a[href^="#"]');
    if (a && planEl.contains(a)) { plan(false); }
    var ext = e.target.closest('a[href^="http"]');
    if (ext) { ext.target = "_blank"; ext.rel = "noopener"; }
  });

  document.addEventListener("keydown", function (e) {
    if (e.altKey || e.ctrlKey || e.metaKey) { return; }
    var key = e.key;
    if (!planEl.hidden) {
      if (key === "Escape" || key === "p") { e.preventDefault(); plan(false); }
      return;
    }
    if (key === "ArrowRight" || key === " " || key === "PageDown") { e.preventDefault(); suivant(); }
    else if (key === "ArrowLeft" || key === "PageUp") { e.preventDefault(); precedent(); }
    else if (key === "Escape") { if (!dansLeFil(courante)) { e.preventDefault(); aller(depuis); } }
    else if (key === "p" || key === "P") { e.preventDefault(); plan(true); }
    else if (key === "f" || key === "F") { e.preventDefault(); pleinEcran(); }
    else if (key === "Enter") {
      var vers = document.activeElement && document.activeElement.closest && document.activeElement.closest("[data-vers]");
      if (vers) { e.preventDefault(); aller(vers.getAttribute("data-vers")); }
    }
  });

  // Balayage horizontal sur écran tactile : vers la gauche = suivant, vers la droite = précédent.
  var toucheX = null;
  var toucheY = null;
  scene.addEventListener("touchstart", function (e) {
    if (e.touches.length !== 1) { toucheX = null; return; }
    toucheX = e.touches[0].clientX;
    toucheY = e.touches[0].clientY;
  }, { passive: true });
  scene.addEventListener("touchend", function (e) {
    if (toucheX === null || !e.changedTouches.length) { return; }
    var dx = e.changedTouches[0].clientX - toucheX;
    var dy = e.changedTouches[0].clientY - toucheY;
    toucheX = null;
    if (Math.abs(dx) < 60 || Math.abs(dx) < 2 * Math.abs(dy)) { return; }
    if (dx < 0) { suivant(); } else { precedent(); }
  }, { passive: true });

  window.addEventListener("hashchange", function () { afficher(location.hash.slice(1)); });
  window.addEventListener("resize", mettreAEchelle);

  // Les éléments cliquables se prennent aussi au clavier.
  new MutationObserver(function () {
    canevas.querySelectorAll("[data-vers]").forEach(function (el) {
      if (!el.hasAttribute("tabindex")) { el.setAttribute("tabindex", "0"); el.setAttribute("role", "link"); }
    });
  }).observe(canevas, { childList: true });

  window.deck = {
    aller: aller,
    suivant: suivant,
    precedent: precedent,
    retour: retour,
    plan: plan,
    etat: function () { return { courante: courante, depuis: depuis }; }
  };

  var start = location.hash.slice(1);
  afficher(pages[start] ? start : fil[0]);
  if (!pages[start] && start) { history.replaceState(null, "", "#" + fil[0]); }
})();
