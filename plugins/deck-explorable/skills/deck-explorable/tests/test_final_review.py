import os
import unittest

from helpers import ROOT, Deck

import build
import check

JS = (ROOT / "runtime" / "deck.js").read_text(encoding="utf-8")


class FinalReviewTest(unittest.TestCase):
    def setUp(self):
        self.deck = Deck()

    def tearDown(self):
        self.deck.close()

    def errors(self):
        return check.run(self.deck.path)[0]

    def assertError(self, phrase):
        self.assertTrue(any(phrase in e for e in self.errors()), self.errors())

    def test_duplicate_attribute_refused(self):
        self.deck.edit("fin", "<p>Merci.</p>", '<div style="background:url(https://x.test/b)" style="color:red">x</div><p>Merci.</p>')
        self.assertError("attribut en double: style")

    def test_style_functions_are_allowlisted(self):
        for value in ("background-image:image-set('https://x.test/i.png' 1x)", "background:cross-fade(a, b)",
                      "background:element(#x)", "content:attr(x)"):
            with self.subTest(value=value):
                self.deck.edit("fin", "<p>Merci.</p>", f'<p style="{value}">Merci.</p>')
                self.assertError("style interdit")
                self.deck.edit("fin", f'<p style="{value}">Merci.</p>', "<p>Merci.</p>")

    def test_allowed_style_functions_pass(self):
        self.deck.edit("fin", "<p>Merci.</p>", '<p style="color:rgb(1,2,3); background:linear-gradient(90deg, #fff, #000); transform:translate(-50%, 0)">Merci.</p>')
        self.assertEqual(self.errors(), [])

    def test_svg_paint_only_local_references(self):
        self.deck.edit("fin", "<p>Merci.</p>", '<svg viewBox="0 0 2 2"><rect fill="url(https://x.test/p.svg#g)" width="2" height="2"/></svg><p>Merci.</p>')
        self.assertError("référence externe interdite: fill")

    def test_svg_local_paint_reference_passes(self):
        self.deck.edit("fin", "<p>Merci.</p>", '<svg viewBox="0 0 2 2"><rect fill="url(#g)" width="2" height="2"/></svg><p>Merci.</p>')
        self.assertEqual(self.errors(), [])

    def test_href_outside_a_must_be_local(self):
        self.deck.edit("fin", "<p>Merci.</p>", '<svg viewBox="0 0 2 2"><lineargradient href="https://x.test/g.svg"></lineargradient></svg><p>Merci.</p>')
        self.assertError("lien hors de <a>")

    def test_remote_image_refused(self):
        self.deck.edit("cover", "images/logo.png", "https://x.test/logo.png")
        self.assertError("image hors de images/")

    def test_symlinked_dist_refused(self):
        target = self.deck.path.parent / "ailleurs"
        target.mkdir()
        os.symlink(target, self.deck.path / "dist")
        with self.assertRaises(build.BuildError):
            build.build(self.deck.path)
        self.assertEqual(list(target.iterdir()), [])

    def test_symlinked_dist_file_refused(self):
        victim = self.deck.path.parent / "victime.txt"
        victim.write_text("intact", encoding="utf-8")
        (self.deck.path / "dist").mkdir()
        os.symlink(victim, self.deck.path / "dist" / "deck.html")
        with self.assertRaises(build.BuildError):
            build.build(self.deck.path)
        self.assertEqual(victim.read_text(encoding="utf-8"), "intact")

    def test_detail_remembers_the_thread_page_it_came_from(self):
        # "depuis" follows the thread page the viewer left; the parent chain's root only on a direct load.
        self.assertRegex(JS, r"courante === null[^\n]*racine\(")
        self.assertNotRegex(JS, r"else \{ depuis = racine\(id\) \|\| depuis; \}")


if __name__ == "__main__":
    unittest.main()
