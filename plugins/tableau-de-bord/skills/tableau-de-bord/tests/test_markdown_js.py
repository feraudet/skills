"""Rendu des fichiers OpenSpec dans la vue interne : liens, images, nettoyage, repli sans CDN.

Les fonctions de `modeles/markdown.js` tournent sous node, avec de faux marked et DOMPurify :
le vrai DOMPurify a besoin d'un DOM, absent de node.
"""
import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

MODELES = Path(__file__).resolve().parent.parent / "modeles"
FICHIER = "u => 'https://github.com/o/r/blob/main/' + u"
BRUT = "u => 'https://github.com/o/r/raw/main/' + u"
DEPUIS = "openspec/changes/x/design.md"


def node(script: str):
    if not shutil.which("node"):
        raise unittest.SkipTest("node absent")
    js = "const D = {};\n" + (MODELES / "commun.js").read_text(encoding="utf-8") + "\n" + \
         (MODELES / "markdown.js").read_text(encoding="utf-8") + "\n"
    res = subprocess.run(["node", "-e", js + f"process.stdout.write(JSON.stringify({script}));"],
                         capture_output=True, text=True)
    if res.returncode:
        raise AssertionError(res.stderr)
    return json.loads(res.stdout)


class TestLiens(unittest.TestCase):
    def lien(self, href, depuis=DEPUIS):
        return node(f"cibleLien({json.dumps(href)}, {json.dumps(depuis)}, {FICHIER})")

    def test_http_garde(self):
        self.assertEqual(self.lien("https://exemple.fr/a?b#c"), "https://exemple.fr/a?b#c")
        self.assertEqual(self.lien("HTTP://exemple.fr"), "HTTP://exemple.fr")

    def test_autres_schemas_retires(self):
        for href in ("javascript:alert(1)", " javascript:x", "data:text/html,x", "mailto:a@b.c",
                     "vbscript:x", "//exemple.fr/x", "file:///etc/passwd", "", None):
            self.assertIsNone(self.lien(href), href)

    def test_relatif_vers_la_forge(self):
        self.assertEqual(self.lien("specs/cap/spec.md"),
                         "https://github.com/o/r/blob/main/openspec/changes/x/specs/cap/spec.md")
        self.assertEqual(self.lien("../../../README.md#install"),
                         "https://github.com/o/r/blob/main/README.md#install")
        self.assertEqual(self.lien("./a/../b.md"), "https://github.com/o/r/blob/main/openspec/changes/x/b.md")
        self.assertEqual(self.lien("/docs/a%20b.md"), "https://github.com/o/r/blob/main/docs/a b.md")

    def test_ancre_seule_vers_le_meme_fichier(self):
        self.assertEqual(self.lien("#decisions"), f"https://github.com/o/r/blob/main/{DEPUIS}#decisions")

    def test_sortie_du_repo_retiree(self):
        self.assertIsNone(self.lien("../../../../etc/passwd"))

    def test_sans_forge_retire(self):
        self.assertIsNone(node(f"cibleLien('a.md', {json.dumps(DEPUIS)}, u => null)"))


class TestImages(unittest.TestCase):
    def image(self, src):
        return node(f"cibleImage({json.dumps(src)}, {json.dumps(DEPUIS)}, {BRUT})")

    def test_relative_vers_le_brut_de_la_forge(self):
        self.assertEqual(self.image("img/a.png"), "https://github.com/o/r/raw/main/openspec/changes/x/img/a.png")

    def test_http_garde_autres_retires(self):
        self.assertEqual(self.image("https://exemple.fr/a.png"), "https://exemple.fr/a.png")
        for src in ("data:image/png;base64,AAA", "javascript:x", "../../../../x.png", ""):
            self.assertIsNone(self.image(src), src)


FAUX = """
const noeud = (tag, attrs) => ({ tagName: tag, attrs: { ...attrs },
  getAttribute(n) { return n in this.attrs ? this.attrs[n] : null; },
  hasAttribute(n) { return n in this.attrs; },
  setAttribute(n, v) { this.attrs[n] = String(v); },
  removeAttribute(n) { delete this.attrs[n]; } });
const noeuds = [noeud('A', { href: 'javascript:alert(1)' }), noeud('A', { href: 'specs/c/spec.md' }),
                noeud('A', { href: 'https://e.fr' }), noeud('IMG', { src: 'data:x', srcset: 'a 1x' }),
                noeud('IMG', { src: 'i.png' }), noeud('AREA', { href: 'javascript:x' })];
const appels = [];
const libs = {
  marked: { parse: (t, o) => { appels.push(['parse', o && o.async]); return '<p>' + t + '</p>'; } },
  DOMPurify: {
    hooks: [],
    addHook(n, f) { this.hooks.push([n, f]); },
    removeHook(n) { this.hooks = this.hooks.filter(h => h[0] !== n); },
    sanitize(html, cfg) { appels.push(['sanitize', html, !!cfg]);
      for (const [n, f] of this.hooks) if (n === 'afterSanitizeAttributes') noeuds.forEach(x => f(x));
      return 'PROPRE'; } } };
"""


class TestRendu(unittest.TestCase):
    def rendu(self, libs: str):
        return node("(() => {" + FAUX + f"const html = rendreMd('# T <b>', {json.dumps(DEPUIS)}, {FICHIER}, "
                    f"{BRUT}, {libs}); return {{ html, appels, attrs: noeuds.map(n => n.attrs), "
                    "hooks: libs.DOMPurify.hooks.length }; })()")

    def test_chaque_rendu_passe_par_dompurify(self):
        r = self.rendu("libs")
        self.assertEqual(r["html"], "PROPRE")
        self.assertEqual([a[0] for a in r["appels"]], ["parse", "sanitize"])
        self.assertEqual(r["appels"][0][1], False)  # marked synchrone
        self.assertEqual(r["hooks"], 0)  # le hook ne survit pas au rendu

    def test_liens_et_images_reecrits(self):
        a_js, a_rel, a_http, img_data, img_rel, area = self.rendu("libs")["attrs"]
        self.assertEqual(a_js, {})
        self.assertEqual(a_rel, {"href": "https://github.com/o/r/blob/main/openspec/changes/x/specs/c/spec.md",
                                 "target": "_blank", "rel": "noopener noreferrer"})
        self.assertEqual(a_http, {"href": "https://e.fr", "target": "_blank", "rel": "noopener noreferrer"})
        self.assertNotIn("src", img_data)
        self.assertNotIn("srcset", img_data)
        self.assertEqual(img_rel["src"], "https://github.com/o/r/raw/main/openspec/changes/x/i.png")
        self.assertEqual(img_rel["referrerpolicy"], "no-referrer")
        self.assertEqual(area, {})

    def test_sans_cdn_texte_brut_echappe(self):
        for libs in ("{}", "{ marked: libs.marked }", "{ DOMPurify: libs.DOMPurify }"):
            html = self.rendu(libs)["html"]
            self.assertEqual(html, '<pre class="md-brut"># T &lt;b&gt;</pre>', libs)

    def test_erreur_de_marked_texte_brut(self):
        r = node("(() => {" + FAUX + "libs.marked.parse = () => { throw new Error('x'); };"
                 f"return rendreMd('<i>', 'a.md', {FICHIER}, {BRUT}, libs); }})()")
        self.assertEqual(r, '<pre class="md-brut">&lt;i&gt;</pre>')


class TestTaille(unittest.TestCase):
    def test_taille_lisible(self):
        self.assertEqual(node("[0, 900, 2048, 1572864].map(tailleLisible)"),
                         ["0 o", "900 o", "2 ko", "1,5 Mo"])


class TestGabaritInterne(unittest.TestCase):
    PAGE = (MODELES / "interne.html").read_text(encoding="utf-8")

    def test_liens_du_change_vers_la_section(self):
        for libelle in ("'spec'", "'plan'", "'tâches'", "'design'"):
            self.assertRegex(self.PAGE, r"lienMd\([^)]*\), " + re.escape(libelle) + r"\)|lienMd\([^;]*" + re.escape(libelle))
        self.assertIn("data-md=", self.PAGE)
        self.assertIn("voir sur GitHub", self.PAGE)

    def test_pas_de_tiret_pour_une_date_vide(self):
        # dfr('') vaut '-' : la date n'est écrite que si elle existe.
        self.assertEqual(self.PAGE.count("${dfr(s.date)}"), 1)
        self.assertIn("${s.date ? `<span class=\"mono\">${dfr(s.date)}</span>` : ''}", self.PAGE)

    def test_section_spec_openspec_apres_l_avancement(self):
        self.assertIn("poser('openspec', 'Spec OpenSpec'", self.PAGE)
        self.assertLess(self.PAGE.index("poser('specs'"), self.PAGE.index("poser('openspec'"))
        self.assertLess(self.PAGE.index("poser('openspec'"), self.PAGE.index("poser('fait'"))
        self.assertIn("__JS_MARKDOWN__", self.PAGE)
        self.assertIn("__CSS_MARKDOWN__", self.PAGE)


if __name__ == "__main__":
    unittest.main()
