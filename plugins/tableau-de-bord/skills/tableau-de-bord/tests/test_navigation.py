"""Navigation de la vue interne : barre de sections collée en haut, en-tête qui part au défilement.

La barre doit rester en haut pour aider à la navigation ; l'en-tête disparaît au défilement
et réapparaît de retour en haut.
"""
import json
import re
import shutil
import subprocess
import unittest
from pathlib import Path

MODELES = Path(__file__).resolve().parent.parent / "modeles"
CSS = (MODELES / "commun.css").read_text(encoding="utf-8")
JS = (MODELES / "commun.js").read_text(encoding="utf-8")
INTERNE = (MODELES / "interne.html").read_text(encoding="utf-8")


def regle(selecteur: str, texte: str = CSS) -> str:
    m = re.search(re.escape(selecteur) + r"\s*\{([^}]*)\}", texte)
    return m.group(1) if m else ""


def node(script: str):
    if not shutil.which("node"):
        raise unittest.SkipTest("node absent")
    res = subprocess.run(["node", "-e", "const D = {};\n" + JS +
                          f"\nprocess.stdout.write(JSON.stringify({script}));"],
                         capture_output=True, text=True)
    if res.returncode:
        raise AssertionError(res.stderr)
    return json.loads(res.stdout)


class BarreCollee(unittest.TestCase):
    def test_barre_collee_en_haut_avec_fond_opaque(self):
        r = regle("nav.toc")
        self.assertIn("position: sticky", r)
        self.assertIn("top: env(safe-area-inset-top, 0px)", r)
        self.assertIn("background: var(--bg)", r)
        self.assertIn("z-index", r)

    def test_ombre_une_fois_collee(self):
        self.assertIn("box-shadow", regle("nav.toc.colle"))

    def test_section_active_mise_en_evidence(self):
        self.assertTrue(regle('nav.toc a[aria-current="true"]'))

    def test_ancres_sous_la_barre(self):
        self.assertRegex(CSS, r"section\.card[^{]*\{[^}]*scroll-margin-top: calc\(var\(--toc-h")

    def test_defilement_horizontal_a_390px(self):
        m = re.search(r"@media \(max-width: 600px\) \{(.*?)\}\s*\}", CSS, re.S)
        self.assertTrue(m, "règle mobile de la barre absente")
        self.assertIn("flex-wrap: nowrap", m.group(1))
        self.assertIn("overflow-x: auto", m.group(1))
        # La page ne s'élargit jamais : la colonne de la grille peut rétrécir sous la barre.
        self.assertIn("grid-template-columns: minmax(0, 1fr)", regle(".wrap"))

    def test_mouvement_reduit_respecte(self):
        self.assertRegex(CSS, r"@media \(prefers-reduced-motion: reduce\)[^{]*\{[^@]*nav\.toc[^}]*transition: none")

    def test_ni_fixed_ni_vh(self):
        for texte in (CSS, INTERNE, JS):
            self.assertNotIn("position: fixed", texte)
            self.assertNotIn("position:fixed", texte)
            self.assertNotRegex(texte, r"\d+(\.\d+)?d?vh\b")


class SectionActive(unittest.TestCase):
    def test_premiere_section_visible_dans_l_ordre(self):
        self.assertEqual(node("sectionActive(['bref','specs','fait'], new Set(['fait','specs']), 'bref')"), "specs")

    def test_aucune_visible_garde_la_precedente(self):
        self.assertEqual(node("sectionActive(['bref','specs'], new Set(), 'specs')"), "specs")


class Branchement(unittest.TestCase):
    def test_interne_branche_la_navigation(self):
        self.assertIn("brancherNavigation()", INTERNE)
        self.assertIn("IntersectionObserver", JS)

    def test_en_tete_reste_dans_le_flux(self):
        # L'en-tête n'est ni collé ni fixé : il part avec le défilement et revient en haut de page.
        self.assertNotIn("sticky", regle(".head"))


if __name__ == "__main__":
    unittest.main()
