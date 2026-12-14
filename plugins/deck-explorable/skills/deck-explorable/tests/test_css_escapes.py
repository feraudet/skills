"""Fourth review: what the check read differed from what the browser does with it."""
import json
import re
import shutil
import unittest

from helpers import Deck

import build
import check


class CssEscapeTest(unittest.TestCase):
    def setUp(self):
        self.deck = Deck()

    def tearDown(self):
        self.deck.close()

    def errors(self):
        return check.run(self.deck.path)[0]

    def test_escaped_url_in_svg_paint_refused(self):
        # The CSS parser reads "ur\l(" and "\75 rl(" as "url(": the browser fetched the remote SVG.
        for name, value in (("fill", "ur\\l(https://x.test/p.svg#g)"), ("stroke", "\\75 rl(https://x.test/p.svg#g)"),
                            ("clip-path", "\\55 RL(https://x.test/c.svg#c)"),
                            ("marker-end", "u\\72 l(https://x.test/m.svg#m)")):
            with self.subTest(name=name):
                body = f'<svg viewBox="0 0 2 2"><rect {name}="{value}" width="2" height="2"/></svg><p>Merci.</p>'
                self.deck.edit("fin", "<p>Merci.</p>", body)
                self.assertTrue(any(f"référence externe interdite: {name}" in e for e in self.errors()), self.errors())
                self.deck.edit("fin", body, "<p>Merci.</p>")

    def test_plain_svg_paint_passes(self):
        self.deck.edit("fin", "<p>Merci.</p>", '<svg viewBox="0 0 2 2"><rect fill="rgb(1, 2, 3)" stroke="#FFF" '
                       'clip-path="url(#c)" width="2" height="2"/><rect fill="none" stroke="currentColor"/></svg>'
                       '<p>Merci.</p>')
        self.assertEqual(self.errors(), [])

    def test_image_with_escaped_character_is_inlined(self):
        # html.escape turned "a&b.png" into "a&amp;b.png": the build missed it and the browser requested it.
        shutil.copy(self.deck.path / "images" / "logo.png", self.deck.path / "images" / "a&b.png")
        self.deck.edit("fin", "<p>Merci.</p>", '<img src="images/a&amp;b.png" alt="x"><p>Merci.</p>')
        self.assertEqual(self.errors(), [])
        out = build.build(self.deck.path).read_text(encoding="utf-8")
        self.assertNotIn('src="images/', out)

    def test_title_cannot_swallow_the_runtime_script(self):
        # "<!--<script>" in the JSON data puts the tokenizer in its double-escaped state: deck.js never runs.
        self.deck.meta(titre="x <!--<script> y")
        out = build.build(self.deck.path).read_text(encoding="utf-8")
        data = re.search(r'<script id="deck-data" type="application/json">(.*?)</script>', out, re.S).group(1)
        self.assertNotIn("<", data)
        self.assertEqual(json.loads(data)["titre"], "x <!--<script> y")


if __name__ == "__main__":
    unittest.main()
