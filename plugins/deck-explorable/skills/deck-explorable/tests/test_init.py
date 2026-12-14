import json
import tempfile
import unittest
from pathlib import Path

import helpers  # noqa: F401  (adds scripts/ to the path)

import check
import init


class InitTest(unittest.TestCase):
    def test_init_creates_a_valid_deck(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "deck"
            init.init(folder, "Mon deck")
            self.assertEqual(check.run(folder)[0], [])
            meta = json.loads((folder / "deck.json").read_text(encoding="utf-8"))
            self.assertEqual(meta["titre"], "Mon deck")
            self.assertEqual(meta["fil"], ["cover"])
            self.assertTrue((folder / "images").is_dir())
            self.assertIn("dist/", (folder / ".gitignore").read_text(encoding="utf-8"))

    def test_init_refuses_existing_deck(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "deck"
            init.init(folder, "Mon deck")
            with self.assertRaises(FileExistsError):
                init.init(folder, "Autre")

    def test_init_escapes_the_title_in_the_cover(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "deck"
            init.init(folder, "A <b> & B")
            cover = (folder / "pages" / "cover.html").read_text(encoding="utf-8")
            self.assertIn("A &lt;b&gt; &amp; B", cover)
            self.assertEqual(check.run(folder)[0], [])


if __name__ == "__main__":
    unittest.main()
