import unittest

from helpers import Deck

import build
import check


class SecurityTest(unittest.TestCase):
    def setUp(self):
        self.deck = Deck()

    def tearDown(self):
        self.deck.close()

    def assertError(self, phrase):
        errors = check.run(self.deck.path)[0]
        self.assertTrue(any(phrase in e for e in errors), errors)

    def test_theme_color_must_be_a_color(self):
        self.deck.meta(theme={"accent": "red;}</style><script>alert(1)</script>"})
        self.assertError("thème: couleur invalide pour accent")

    def test_theme_font_must_be_a_plain_name(self):
        self.deck.meta(theme={"police_titres": "X'}</style><script>alert(1)</script>"})
        self.assertError("thème: police invalide pour police_titres")

    def test_unknown_theme_key_refused(self):
        self.deck.meta(theme={"fond": "#FFFFFF", "autre": "#000000"})
        self.assertError("thème: clé inconnue: autre")

    def test_build_never_injects_a_bad_theme(self):
        self.deck.meta(theme={"accent": "red;}</style><script>alert(1)</script>"})
        with self.assertRaises(build.BuildError):
            build.build(self.deck.path)

    def test_dangerous_tags_refused(self):
        for tag in ("iframe", "object", "embed", "meta", "link", "base", "form", "style", "frame",
                    "foreignobject", "animate", "set"):
            with self.subTest(tag=tag):
                self.deck.edit("fin", "<p>Merci.</p>", f"<{tag}></{tag}><p>Merci.</p>")
                self.assertError(f"balise interdite: {tag}")
                self.deck.edit("fin", f"<{tag}></{tag}>", "")

    def test_svg_allowed_but_xlink_href_checked(self):
        self.deck.edit("fin", "<p>Merci.</p>", '<svg viewBox="0 0 10 10"><rect width="10" height="10"/></svg><p>Merci.</p>')
        self.assertEqual(check.run(self.deck.path)[0], [])
        self.deck.edit("fin", "<rect", '<a xlink:href="javascript:alert(1)"><rect')
        self.assertError("URL javascript interdite")

    def test_srcdoc_and_formaction_refused(self):
        self.deck.edit("fin", "<p>Merci.</p>", '<p srcdoc="x" formaction="y">Merci.</p>')
        self.assertError("attribut interdit: srcdoc")
        self.assertError("attribut interdit: formaction")

    def test_only_safe_link_schemes(self):
        for href in ("data:text/html,x", "vbscript:x", "file:///etc/passwd", "http://exemple.test"):
            with self.subTest(href=href):
                self.deck.edit("fin", "Merci.", f'<a href="{href}">x</a>')
                self.assertError("lien interdit")
                self.deck.edit("fin", f'<a href="{href}">x</a>', "Merci.")

    def test_upper_case_src_cannot_escape_images(self):
        self.deck.edit("cover", 'src="images/logo.png"', 'SRC="images/../../../../etc/hosts"')
        self.assertError("image hors de images/")

    def test_build_inlines_only_checked_images(self):
        # A single-quoted src is read by the check; the build must inline the same path, not skip it.
        self.deck.edit("cover", 'src="images/logo.png"', "src='images/logo.png'")
        out = build.build(self.deck.path).read_text(encoding="utf-8")
        self.assertNotIn("images/logo.png", out)
        self.assertIn("data:image/png;base64,", out)

    def test_symlink_out_of_images_refused(self):
        link = self.deck.path / "images" / "lien.png"
        link.symlink_to("/etc/hosts")
        self.deck.edit("cover", "images/logo.png", "images/lien.png")
        self.assertError("image hors de images/")


if __name__ == "__main__":
    unittest.main()
