import os
import re
import unittest

from helpers import OK, Deck

import build


class BuildTest(unittest.TestCase):
    def setUp(self):
        self.deck = Deck()

    def tearDown(self):
        self.deck.close()

    def built(self):
        return build.build(self.deck.path).read_text(encoding="utf-8")

    def test_one_template_per_page(self):
        out = self.built()
        for pid in ("cover", "archi", "securite", "egress", "fin"):
            self.assertEqual(out.count(f'<template data-page="{pid}">'), 1, pid)
        self.assertEqual(out.count("<template data-page="), 5)

    def test_build_is_stable(self):
        first = self.built()
        self.assertEqual(first, self.built())

    def test_no_network_reference(self):
        out = self.built()
        self.assertNotIn("http://", out)
        for url in re.findall(r"https://[^\s\"')]+", out):
            self.assertTrue(url.startswith(("https://fonts.googleapis.com", "https://fonts.gstatic.com")), url)

    def test_images_inlined(self):
        out = self.built()
        self.assertIn('src="data:image/png;base64,', out)
        self.assertNotIn('src="images/logo.png"', out)

    def test_deck_data_lists_thread_and_parents(self):
        out = self.built()
        self.assertIn('<script id="deck-data" type="application/json">', out)
        self.assertIn('"fil": ["cover", "archi", "fin"]', out)
        self.assertIn('"egress": {"titre": "Egress", "parent": "securite", "liens": ["fin", "securite"]}', out)

    def test_deck_data_lists_each_page_links(self):
        out = self.built()
        self.assertIn('"archi": {"titre": "Architecture", "parent": null, "liens": ["securite"]}', out)

    def test_check_failure_stops_build(self):
        self.deck.edit("archi", "<h2", '<p><a href="#nope">x</a></p><h2')
        with self.assertRaises(build.BuildError) as ctx:
            build.build(self.deck.path)
        self.assertIn("lien vers une page absente: nope", str(ctx.exception))

    def test_over_15_mb_refused(self):
        big = self.deck.path / "images" / "big.png"
        big.write_bytes(os.urandom(12 * 1024 * 1024))
        self.deck.edit("fin", "<p>Merci.</p>", '<p>Merci.</p><img src="images/big.png" alt="">')
        with self.assertRaises(build.BuildError) as ctx:
            build.build(self.deck.path)
        self.assertIn("15 Mo", str(ctx.exception))

    def test_theme_variables(self):
        out = self.built()
        self.assertIn("--accent:#2F80ED", out)
        self.assertIn("--police-titres:'Space Grotesk'", out)
        self.assertIn("prefers-color-scheme: dark", out)
        self.assertIn(':root[data-theme="dark"]', out)

    def test_title_and_markers_replaced(self):
        out = self.built()
        self.assertIn("<title>Deck de test</title>", out)
        self.assertNotRegex(out, r"DECK_(CSS|THEME|JS|DATA|PAGES|TITLE)")

    def test_page_text_is_escaped_in_title(self):
        self.deck.meta(titre="A <b> & B")
        self.assertIn("<title>A &lt;b&gt; &amp; B</title>", self.built())

    def test_favicon_is_inlined(self):
        self.assertIn('<link rel="icon" href="data:image/png;base64,', self.built())

    def test_phone_overrides_inline_font_sizes(self):
        out = self.built()
        phone = out[out.index("@media (max-width: 700px)"):]
        self.assertRegex(phone, r"\.page h1[^{]*\{[^}]*font-size:\s*\d+px\s*!important")
        self.assertRegex(phone, r"\.page p[^{]*\{[^}]*font-size:\s*\d+px\s*!important")
        self.assertIn("overflow-wrap: anywhere", phone)

    def test_pill_link_keeps_white_text(self):
        self.assertRegex(self.built(), r"\.page a\.pastille\s*\{[^}]*color:\s*#fff")

    def test_tight_table_brick(self):
        self.assertRegex(self.built(), r"\.tableau\.serre th,\s*\.tableau\.serre td\s*\{[^}]*padding:\s*6px")

    def test_phone_overrides_inline_layout(self):
        # Slides imported from a 1920 px canvas carry inline padding, rows and fixed widths.
        out = self.built()
        phone = out[out.index("@media (max-width: 700px)"):]
        self.assertRegex(phone, r"\.page\s*\{[^}]*padding:[^;}]*!important")
        self.assertRegex(phone, r"\.page div\s*\{[^}]*flex-direction:\s*column\s*!important")
        self.assertRegex(phone, r"\.page div\s*\{[^}]*width:\s*auto\s*!important")
        self.assertRegex(phone, r"\.page img\s*\{[^}]*width:\s*100%\s*!important")
        self.assertRegex(phone, r"\.page [^{]*\{[^}]*letter-spacing:\s*normal\s*!important")

    def test_pages_keep_light_colors_in_dark_mode(self):
        # Pages carry inline light backgrounds and dark text: dark variables must never reach them.
        out = self.built()
        dark = out.index(':root[data-theme="dark"]')
        page_vars = out.index(".page{--fond:", dark)
        self.assertIn("--carte:#FFFFFF", out[page_vars:page_vars + 400])
        self.assertIn("--texte:#3D4F61", out[page_vars:page_vars + 400])

    def test_phone_collapses_every_grid(self):
        out = self.built()
        phone = out[out.index("@media (max-width: 700px)"):]
        self.assertRegex(phone, r"\.page div\s*\{[^}]*grid-template-columns:\s*1fr\s*!important")

    def test_phone_stacks_table_cells(self):
        out = self.built()
        phone = out[out.index("@media (max-width: 700px)"):]
        self.assertRegex(phone, r"\.page td,\s*\.page th\s*\{[^}]*display:\s*block\s*!important[^}]*width:\s*auto\s*!important")
        self.assertRegex(phone, r"\.page tr:first-child:has\(th\)\s*\{[^}]*display:\s*none")

    def test_phone_breadcrumb_gets_its_own_lines(self):
        out = self.built()
        phone = out[out.index("@media (max-width: 700px)"):]
        self.assertRegex(phone, r"\.barre\s*\{[^}]*flex-wrap:\s*wrap")
        self.assertRegex(phone, r"\.ariane\s*\{[^}]*flex:\s*1 1 100%")
        self.assertRegex(out, r"\.barre\s*\{[^}]*flex:\s*none")

    def test_phone_keeps_the_detail_marker_on_its_card(self):
        out = self.built()
        phone = out[out.index("@media (max-width: 700px)"):]
        self.assertRegex(phone, r"\.page \[data-vers\]\s*\{[^}]*position:\s*relative\s*!important[^}]*padding-bottom:\s*\d+px\s*!important")

    def test_arrow_brick_turns_down_on_phones(self):
        out = self.built()
        self.assertRegex(out, r"\.fleche\s*\{")
        phone = out[out.index("@media (max-width: 700px)"):]
        self.assertRegex(phone, r"\.page \.fleche\s*\{[^}]*rotate\(90deg\)")

    def test_cli_writes_dist(self):
        path = build.build(self.deck.path)
        self.assertEqual(path, self.deck.path / "dist" / "deck.html")
        self.assertTrue(path.is_file())


if __name__ == "__main__":
    unittest.main()
