"""Shared helpers: copy the valid fixture to a temp folder and change it."""
import json
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
OK = ROOT / "tests" / "fixtures" / "ok"


class Deck:
    """A writable copy of the valid fixture."""

    def __init__(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.path = Path(self._tmp.name) / "deck"
        shutil.copytree(OK, self.path, ignore=shutil.ignore_patterns("dist"))

    def close(self):
        self._tmp.cleanup()

    def page(self, page_id, body, header=""):
        head = f"<!-- {header} -->\n" if header else ""
        (self.path / "pages" / f"{page_id}.html").write_text(
            f'{head}<section class="page" id="{page_id}">\n{body}\n</section>\n', encoding="utf-8")

    def edit(self, page_id, old, new):
        f = self.path / "pages" / f"{page_id}.html"
        text = f.read_text(encoding="utf-8")
        assert old in text, (old, page_id)
        f.write_text(text.replace(old, new), encoding="utf-8")

    def meta(self, **changes):
        f = self.path / "deck.json"
        data = json.loads(f.read_text(encoding="utf-8"))
        data.update(changes)
        f.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
