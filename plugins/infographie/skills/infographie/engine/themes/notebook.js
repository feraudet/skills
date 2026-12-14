/* Redessine les bords du theme "notebook" au trait croque, avec rough.js.
 *
 * Pourquoi un script et pas du CSS : un `border` est parfaitement regulier, et c'est ce qui
 * trahit le rendu machine. rough.js trace le meme rectangle avec l'irregularite d'une main,
 * de facon deterministe puisqu'on lui donne une graine.
 *
 * Il tourne APRES la mise en page : il lit les positions deja calculees par le navigateur,
 * pose un SVG derriere chaque bloc, et neutralise la bordure CSS d'origine.
 */
(function () {
  var rc = null;
  var graine = 1;

  function dessine(el, opts) {
    var r = el.getBoundingClientRect();
    var w = Math.round(r.width), h = Math.round(r.height);
    if (w < 4 || h < 4) return;

    var svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("width", w);
    svg.setAttribute("height", h);
    svg.style.cssText = "position:absolute;left:0;top:0;pointer-events:none;overflow:visible";

    rc = rough.svg(svg);
    var forme = rc.rectangle(2, 2, w - 4, h - 4, {
      stroke: opts.stroke,
      strokeWidth: opts.strokeWidth,
      roughness: opts.roughness,
      bowing: 1.4,
      seed: graine++,
      fill: opts.fill || undefined,
      fillStyle: "solid"
    });
    svg.appendChild(forme);

    // Ne forcer `relative` que si l'element est encore `static`: un noeud radial est
    // positionne en ABSOLU, et l'ecraser le remettait dans le flux, donc en bloc pleine
    // largeur. Mesure le 2026-08-20 sur le premier schema en ceinture, ou tous les
    // noeuds s'etaient etales en barres.
    if (getComputedStyle(el).position === "static") el.style.position = "relative";
    el.style.border = "none";
    el.insertBefore(svg, el.firstChild);
  }

  var trait = "#2f2b26";
  document.querySelectorAll(".panel").forEach(function (el) {
    dessine(el, { stroke: trait, strokeWidth: 3.4, roughness: 1.5 });
  });
  document.querySelectorAll(".card").forEach(function (el) {
    dessine(el, { stroke: trait, strokeWidth: 2.4, roughness: 1.7 });
  });
  document.querySelectorAll(".chip").forEach(function (el) {
    dessine(el, { stroke: trait, strokeWidth: 2.2, roughness: 1.8 });
  });
  document.querySelectorAll(".banner").forEach(function (el) {
    dessine(el, { stroke: trait, strokeWidth: 3.2, roughness: 1.5 });
  });
  // Les noeuds d'une disposition radiale, meme traitement que les cartes.
  document.querySelectorAll(".node").forEach(function (el) {
    dessine(el, { stroke: trait, strokeWidth: 2.4, roughness: 1.7 });
  });

  // Les anneaux: des ellipses croquees, tracees APRES la mise en page pour lire leur
  // taille reelle. Elles portent tout le sens du schema, donc elles sont plus epaisses
  // que le reste, et volontairement irregulieres: une ceinture n'est pas un compas.
  document.querySelectorAll(".ring").forEach(function (el) {
    var r = el.getBoundingClientRect();
    var w = Math.round(r.width), h = Math.round(r.height);
    if (w < 8 || h < 8) return;
    var svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("width", w); svg.setAttribute("height", h);
    svg.style.cssText = "position:absolute;left:0;top:0;pointer-events:none;overflow:visible";
    rc = rough.svg(svg);
    svg.appendChild(rc.ellipse(w / 2, h / 2, w - 6, h - 6, {
      stroke: trait, strokeWidth: 4, roughness: 2.2, bowing: 1.8, seed: graine++
    }));
    el.appendChild(svg);
  });

  document.querySelectorAll(".num").forEach(function (el) {
    var r = el.getBoundingClientRect();
    var d = Math.round(Math.max(r.width, r.height));
    var svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    svg.setAttribute("width", d); svg.setAttribute("height", d);
    svg.style.cssText = "position:absolute;left:0;top:0;pointer-events:none;overflow:visible";
    rc = rough.svg(svg);
    svg.appendChild(rc.circle(d / 2, d / 2, d - 4, {
      stroke: trait, strokeWidth: 2.2, roughness: 1.6, seed: graine++
    }));
    if (getComputedStyle(el).position === "static") el.style.position = "relative";
    el.style.border = "none";
    el.insertBefore(svg, el.firstChild);
  });
})();
