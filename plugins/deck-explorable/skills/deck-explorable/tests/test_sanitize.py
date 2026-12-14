import os
import unittest

from helpers import Deck

import build
import check


class SanitizeTest(unittest.TestCase):
    """The build re-serializes pages from the parsed tokens: the browser gets what the check saw."""

    def setUp(self):
        self.deck = Deck()

    def tearDown(self):
        self.deck.close()

    def errors(self):
        return check.run(self.deck.path)[0]

    def built(self):
        return build.build(self.deck.path).read_text(encoding="utf-8")

    def test_abrupt_comment_cannot_smuggle_markup(self):
        self.deck.edit("fin", "<p>Merci.</p>", '<p>Merci.</p><!--><img src=x onerror=alert(1)>-->')
        if not self.errors():
            out = self.built()
            self.assertNotIn("onerror", out)
            self.assertNotIn("src=x", out)

    def test_comments_are_dropped_from_pages(self):
        self.deck.edit("fin", "<p>Merci.</p>", "<p>Merci.</p><!-- note interne -->")
        self.assertNotIn("note interne", self.built())

    def test_template_end_tag_refused(self):
        self.deck.edit("fin", "<p>Merci.</p>", "</template><p>Merci.</p>")
        self.assertTrue(any("balise interdite: template" in e for e in self.errors()), self.errors())

    def test_raw_text_tags_refused(self):
        for tag in ("noscript", "xmp", "plaintext", "textarea", "title", "template", "math"):
            with self.subTest(tag=tag):
                self.deck.edit("fin", "<p>Merci.</p>", f"<{tag}>x</{tag}><p>Merci.</p>")
                self.assertTrue(any(f"balise interdite: {tag}" in e for e in self.errors()), self.errors())
                self.deck.edit("fin", f"<{tag}>x</{tag}>", "")

    def test_unknown_attribute_refused(self):
        self.deck.edit("fin", "<p>Merci.</p>", '<p ping="https://x.test">Merci.</p>')
        self.assertTrue(any("attribut interdit: ping" in e for e in self.errors()))

    def test_style_url_refused(self):
        self.deck.edit("fin", "<p>Merci.</p>", '<p style="background:url(https://x.test/a.png)">Merci.</p>')
        self.assertTrue(any("style interdit: url(" in e for e in self.errors()), self.errors())

    def test_attribute_values_are_escaped(self):
        self.deck.edit("fin", "<p>Merci.</p>", '<p title="a&quot;&gt;b">Merci &lt;b&gt;.</p>')
        out = self.built()
        self.assertIn('title="a&quot;&gt;b"', out)
        self.assertIn("Merci &lt;b&gt;.", out)

    def test_svg_kept_with_its_attributes(self):
        self.deck.edit("fin", "<p>Merci.</p>",
                       '<svg viewBox="0 0 10 10" aria-label="carré"><rect x="1" y="1" width="8" height="8" fill="#2F80ED"/></svg><p>Merci.</p>')
        self.assertEqual(self.errors(), [])
        out = self.built()
        self.assertIn('viewbox="0 0 10 10"', out.lower())
        self.assertIn('fill="#2F80ED"', out)

    def test_self_closing_html_tag_is_closed_for_the_browser(self):
        # A browser ignores "/>" on an HTML element: <a/> would stay open over the rest of the page.
        self.deck.edit("fin", "<p>Merci.</p>", '<a href="#cover"/><p>Merci.</p>')
        out = self.built()
        self.assertIn('<a href="#cover"></a><p>Merci.</p>', out)
        self.assertNotIn('<a href="#cover"/>', out)

    def test_self_closing_svg_element_kept(self):
        self.deck.edit("fin", "<p>Merci.</p>", '<svg viewBox="0 0 2 2"><rect width="2" height="2"/></svg><p>Merci.</p>')
        self.assertIn('<rect width="2" height="2"/>', self.built())

    def test_symlinked_images_folder_refused(self):
        images = self.deck.path / "images"
        for f in images.iterdir():
            f.unlink()
        images.rmdir()
        os.symlink("/etc", images)
        self.deck.edit("cover", "images/logo.png", "images/hosts")
        self.assertTrue(any("image hors de images/" in e for e in self.errors()), self.errors())

    def test_symlinked_page_refused(self):
        (self.deck.path / "pages" / "lien.html").symlink_to("/etc/hosts")
        self.assertTrue(any("pages/lien.html: lien symbolique interdit" in e for e in self.errors()), self.errors())


if __name__ == "__main__":
    unittest.main()
