import unittest

from helpers import OK, Deck

import check
import deck_model


class CheckTest(unittest.TestCase):
    def setUp(self):
        self.deck = Deck()

    def tearDown(self):
        self.deck.close()

    def errors(self):
        return check.run(self.deck.path)[0]

    def warnings(self):
        return check.run(self.deck.path)[1]

    def assertError(self, phrase, file=None):
        errs = self.errors()
        self.assertTrue(any(phrase in e and (file is None or e.startswith(file)) for e in errs), errs)

    def test_valid_deck_has_no_error(self):
        self.assertEqual(check.run(OK), ([], []))

    def test_empty_fil(self):
        self.deck.meta(fil=[], sections=[])
        self.assertError("fil vide", "deck.json")

    def test_fil_id_without_file(self):
        self.deck.meta(fil=["cover", "archi", "fin", "absente"])
        self.assertError("page du fil sans fichier: absente", "deck.json")

    def test_section_starts_outside_fil(self):
        self.deck.meta(sections=[{"titre": "X", "debut": "securite"}])
        self.assertError("section hors du fil: securite", "deck.json")

    def test_broken_internal_link(self):
        self.deck.edit("archi", "<h2", '<p><a href="#nope">x</a></p><h2')
        self.assertError("lien vers une page absente: nope", "pages/archi.html")

    def test_unreachable_page(self):
        self.deck.page("orpheline", "<p>Seule.</p>")
        self.assertError("page inatteignable", "pages/orpheline.html")

    def test_unknown_declared_parent(self):
        self.deck.edit("egress", "parent: securite", "parent: inconnu")
        self.assertError("parent inconnu: inconnu", "pages/egress.html")

    def test_declared_parent_cycle(self):
        self.deck.edit("securite", "<!-- titre: Sécurité -->", "<!-- titre: Sécurité | parent: egress -->")
        self.assertError("cycle de parents", "pages/")

    def test_too_many_elements(self):
        self.deck.edit("fin", "<p>Merci.</p>", "<b>x</b>" * 199)
        self.assertError("trop d'éléments: 201", "pages/fin.html")

    def test_too_many_words(self):
        self.deck.edit("fin", "Merci.", " ".join(["mot"] * 1200))
        self.assertError("trop de mots: 1201", "pages/fin.html")

    def test_font_size_under_20(self):
        self.deck.edit("fin", "<p>", '<p style="font-size:18px">')
        self.assertError("texte sous 20 px: 18px", "pages/fin.html")

    def test_em_dash_refused(self):
        self.deck.edit("fin", "Merci.", "Merci " + chr(0x2014) + " fin.")
        self.assertError("tiret cadratin", "pages/fin.html")

    def test_en_dash_refused(self):
        self.deck.edit("fin", "Merci.", "Merci " + chr(0x2013) + " fin.")
        self.assertError("tiret demi-cadratin", "pages/fin.html")

    def test_script_refused(self):
        self.deck.edit("fin", "<p>", "<script>alert(1)</script><p>")
        self.assertError("script interdit", "pages/fin.html")

    def test_on_attribute_refused(self):
        self.deck.edit("fin", "<p>", '<p onclick="x()">')
        self.assertError("attribut interdit: onclick", "pages/fin.html")

    def test_javascript_url_refused(self):
        self.deck.edit("fin", "Merci.", '<a href="javascript:alert(1)">x</a>')
        self.assertError("URL javascript interdite", "pages/fin.html")

    def test_image_outside_images_refused(self):
        self.deck.edit("cover", "images/logo.png", "/tmp/logo.png")
        self.assertError("image hors de images/: /tmp/logo.png", "pages/cover.html")

    def test_missing_image_refused(self):
        self.deck.edit("cover", "images/logo.png", "images/absente.png")
        self.assertError("image absente: images/absente.png", "pages/cover.html")

    def test_depth_over_three_is_a_warning(self):
        self.deck.edit("egress", "</section>", '<p><a href="#n2">n2</a></p></section>')
        self.deck.page("n2", '<p><a href="#egress">r</a> <a href="#n3">n3</a></p>')
        self.deck.page("n3", '<p><a href="#n2">r</a></p>')
        self.assertEqual(self.errors(), [])
        self.assertTrue(any(w.startswith("pages/n3.html") and "profondeur 4" in w for w in self.warnings()), self.warnings())

    def test_no_back_link_needed(self):
        # The runtime's Retour button follows the path actually taken: a fixed back link would contradict it.
        self.deck.edit("securite", '<p><a href="#archi">Retour à l\'architecture</a></p>', "")
        self.assertEqual(check.run(self.deck.path), ([], []))

    def test_thread_page_without_a_way_in_is_a_warning(self):
        # Every slide of the thread lets the viewer dig into a subject, except the first and the last.
        self.deck.page("milieu", "<h2>Sans lien</h2>")
        self.deck.meta(fil=["cover", "archi", "milieu", "fin"])
        self.assertEqual(self.errors(), [])
        self.assertTrue(any(w.startswith("pages/milieu.html") and "aucun élément cliquable" in w for w in self.warnings()),
                        self.warnings())

    def test_parent_chosen_breadth_first_from_the_thread(self):
        # c and d cite each other, d is reached from e, e from the thread: no parent loop, shortest path wins.
        self.deck.edit("fin", "<p>Merci.</p>", '<p><a href="#e">e</a></p>')
        self.deck.page("e", '<p><a href="#d">d</a></p>')
        self.deck.page("d", '<p><a href="#c">c</a></p>')
        self.deck.page("c", '<p><a href="#d">d</a></p>')
        deck = deck_model.load(self.deck.path)
        self.assertEqual((deck.pages["e"].parent, deck.pages["d"].parent, deck.pages["c"].parent), ("fin", "e", "d"))
        self.assertFalse(any("cycle" in e for e in self.errors()), self.errors())

    def test_declared_parent_wins(self):
        self.deck.edit("archi", "<h2", '<p><a href="#egress">x</a></p><h2')
        deck = deck_model.load(self.deck.path)
        self.assertEqual(deck.pages["egress"].parent, "securite")

    def test_first_linking_page_is_the_parent(self):
        deck = deck_model.load(OK)
        self.assertEqual(deck.pages["securite"].parent, "archi")
        self.assertIsNone(deck.pages["archi"].parent)
        self.assertEqual(deck.pages["egress"].titre, "Egress")

    def test_mutual_links_are_not_a_cycle(self):
        self.deck.page("a", '<p><a href="#b">b</a> <a href="#archi">r</a></p>')
        self.deck.page("b", '<p><a href="#a">a</a></p>')
        self.deck.edit("archi", "<h2", '<p><a href="#a">a</a></p><h2')
        self.assertEqual(self.errors(), [])
        self.assertEqual(deck_model.load(self.deck.path).pages["b"].parent, "a")

    def test_bad_file_name_refused(self):
        (self.deck.path / "pages" / "Égress.html").write_text('<section class="page" id="Égress"></section>', encoding="utf-8")
        self.assertError("nom de page invalide: Égress", "pages/Égress.html")

    def test_section_id_must_match_file(self):
        self.deck.edit("fin", 'id="fin"', 'id="autre"')
        self.assertError("id de section différent du fichier", "pages/fin.html")


if __name__ == "__main__":
    unittest.main()
