import re
import unittest

from helpers import ROOT

JS = (ROOT / "runtime" / "deck.js").read_text(encoding="utf-8")


class RuntimeStaticTest(unittest.TestCase):
    def test_exposes_the_deck_api(self):
        self.assertIn("window.deck", JS)
        for name in ("aller", "suivant", "precedent", "retour", "plan"):
            self.assertRegex(JS, rf"\b{name}\s*[:(]", name)

    def test_handles_the_keys(self):
        for key in ('"ArrowRight"', '"ArrowLeft"', '"Escape"', '"p"', '"f"', '" "'):
            self.assertIn(key, JS, key)

    def test_touch_navigation(self):
        shell = (ROOT / "runtime" / "deck.html").read_text(encoding="utf-8")
        self.assertIn('data-action="precedent"', shell)
        self.assertIn('data-action="suivant"', shell)
        self.assertIn('nom === "precedent"', JS)
        self.assertIn('nom === "suivant"', JS)
        self.assertIn('"touchstart"', JS)
        self.assertIn('"touchend"', JS)

    def test_breadcrumb_follows_the_path_taken(self):
        # The breadcrumb shows the path actually followed, then the other pages leading here.
        self.assertIn("var chemin = []", JS)
        self.assertIn("Aussi depuis", JS)
        self.assertRegex(JS, r"function entrees\(")
        self.assertRegex(JS, r"chemin\.slice\(0, ")

    def test_tall_page_is_fitted_not_cut(self):
        # A page taller than the 1080 px canvas is shrunk to fit, never cut at the bottom.
        self.assertRegex(JS, r"function ajusterHauteur\(")
        self.assertIn("scrollHeight", JS)
        self.assertRegex(JS, r"canevas\.style\.height\s*=")

    def test_follows_the_hash(self):
        self.assertIn('"hashchange"', JS)

    def test_no_network_nor_eval(self):
        for bad in ("fetch(", "XMLHttpRequest", "eval(", "new Function"):
            self.assertNotIn(bad, JS, bad)

    def test_pages_come_from_templates_only(self):
        self.assertIn("template[data-page", JS)
        self.assertNotRegex(JS, r"\.innerHTML\s*=(?!\s*\"\")")
        self.assertNotIn("insertAdjacentHTML", JS)

    def test_storage_is_guarded(self):
        for m in re.finditer(r"sessionStorage", JS):
            before = JS[max(0, m.start() - 200):m.start()]
            self.assertIn("try", before)


if __name__ == "__main__":
    unittest.main()
