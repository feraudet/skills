import json
import tempfile
import unittest
from pathlib import Path

import helpers  # noqa: F401

import check
import from_slides

PNG = (helpers.OK / "images" / "logo.png").read_bytes()

COVER = """<section id="cover" data-transition="fade" style="background:#1B2A4A; color:#F5F7FA; padding:128px; display:flex">
<h1 style="font-size:100px">Le deck</h1>
<aside>Notes du présentateur.</aside>
</section>"""

PLAN = """<section id="plan" data-transition="fade" style="background:#F5F7FA; padding:88px 128px 160px; display:flex; flex-direction:column">
<h2 style="font-size:52px">Le plan</h2>
<img src="/_blob/abc123" alt="Schéma" style="width:1664px; height:600px; object-fit:contain">
<x-icon name="Lock" style="color:#2F80ED; width:48px; height:48px"></x-icon>
<x-shape kind="rect" style="background:#27C3A8; width:200px; height:20px"></x-shape>
<p style="position:absolute; left:128px; bottom:64px; width:1664px; font-size:24px">Pied</p>
</section>"""


class FromSlidesTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.slides = root / "slides"
        (self.slides / "project" / "slides").mkdir(parents=True)
        (self.slides / "project" / "deck.json").write_text(json.dumps({
            "v": 4, "title": "Mon deck Slides", "cover": "cover", "order": ["cover", "plan"],
            "sections": {"s1": {"description": "Début", "start": "cover"}, "s2": {"description": "Suite", "start": "plan"}},
        }), encoding="utf-8")
        (self.slides / "project" / "slides" / "cover.html").write_text(COVER, encoding="utf-8")
        (self.slides / "project" / "slides" / "plan.html").write_text(PLAN, encoding="utf-8")
        self.blob = root / "abc123.png"
        self.blob.write_bytes(PNG)
        self.out = root / "deck"
        self.warnings = from_slides.convert(self.slides, self.out, {"abc123": self.blob})

    def tearDown(self):
        self.tmp.cleanup()

    def page(self, pid):
        return (self.out / "pages" / f"{pid}.html").read_text(encoding="utf-8")

    def test_order_becomes_fil(self):
        meta = json.loads((self.out / "deck.json").read_text(encoding="utf-8"))
        self.assertEqual(meta["fil"], ["cover", "plan"])
        self.assertEqual(meta["titre"], "Mon deck Slides")

    def test_sections_mapped(self):
        meta = json.loads((self.out / "deck.json").read_text(encoding="utf-8"))
        self.assertEqual(meta["sections"], [{"titre": "Début", "debut": "cover"}, {"titre": "Suite", "debut": "plan"}])

    def test_blob_image_rewritten(self):
        self.assertIn('src="images/abc123.png"', self.page("plan"))
        self.assertEqual((self.out / "images" / "abc123.png").read_bytes(), PNG)

    def test_aside_dropped(self):
        self.assertNotIn("Notes du présentateur", self.page("cover"))

    def test_section_becomes_a_page(self):
        cover = self.page("cover")
        self.assertIn('<section class="page" id="cover"', cover)
        self.assertNotIn("data-transition", cover)

    def test_slides_elements_converted(self):
        plan = self.page("plan")
        self.assertNotIn("x-icon", plan)
        self.assertNotIn("x-shape", plan)
        self.assertIn('style="background:#27C3A8; width:200px; height:20px"', plan)
        self.assertTrue(any("x-icon" in w for w in self.warnings), self.warnings)

    def test_missing_blob_warns(self):
        out = Path(self.tmp.name) / "deck2"
        warnings = from_slides.convert(self.slides, out, {})
        self.assertTrue(any("image absente: abc123" in w for w in warnings), warnings)
        self.assertEqual(check.run(out)[0], [])

    def test_result_passes_check(self):
        self.assertEqual(check.run(self.out)[0], [])

    def test_slide_id_cannot_escape_the_deck(self):
        meta_file = self.slides / "project" / "deck.json"
        meta = json.loads(meta_file.read_text(encoding="utf-8"))
        meta["order"] = ["cover", "../../evil"]
        meta_file.write_text(json.dumps(meta), encoding="utf-8")
        (self.slides / "evil.html").write_text(COVER.replace('id="cover"', 'id="evil"'), encoding="utf-8")
        out = Path(self.tmp.name) / "deck3"
        warnings = from_slides.convert(self.slides, out, {})
        self.assertFalse((Path(self.tmp.name) / "evil.html").exists())
        self.assertFalse(any(p.name == "evil.html" for p in Path(self.tmp.name).rglob("evil.html") if "slides" not in p.parts))
        self.assertTrue(any("id de diapo invalide" in w for w in warnings), warnings)

    def test_blob_id_cannot_escape_images(self):
        plan = self.slides / "project" / "slides" / "plan.html"
        plan.write_text(PLAN.replace("/_blob/abc123", "/_blob/../../../evil"), encoding="utf-8")
        out = Path(self.tmp.name) / "deck4"
        warnings = from_slides.convert(self.slides, out, {"../../../evil": self.blob})
        self.assertFalse((Path(self.tmp.name) / "evil.png").exists())
        self.assertTrue(any("id d'image invalide" in w for w in warnings), warnings)

    def test_kicker_becomes_the_breadcrumb_title(self):
        plan = self.slides / "project" / "slides" / "plan.html"
        plan.write_text(PLAN.replace('<h2 style="font-size:52px">Le plan</h2>',
                                     '<p style="font-size:24px">Le périmètre</p><h2 style="font-size:52px">Un titre de diapo très long qui ne tient pas dans un fil d\'Ariane</h2>'),
                        encoding="utf-8")
        out = Path(self.tmp.name) / "deck5"
        from_slides.convert(self.slides, out, {"abc123": self.blob})
        page = (out / "pages" / "plan.html").read_text(encoding="utf-8")
        self.assertTrue(page.startswith("<!-- titre: Le périmètre -->"), page[:80])

    def test_refuses_existing_deck(self):
        with self.assertRaises(FileExistsError):
            from_slides.convert(self.slides, self.out, {})


if __name__ == "__main__":
    unittest.main()
