import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.aide import repo_demo, ARTIFACT
from tdb.config import charger_config
from tdb.documents import lire_documents

URL1 = f"{ARTIFACT}AbC123dEf456gHi789"
URL2 = f"{ARTIFACT}Zz9yX8wV7uT6sR5q"


def git(d, *args):
    subprocess.run(["git", *args], cwd=d, check=True, capture_output=True)


def demo(t):
    return repo_demo(Path(t), [
        ("docs", {"docs/guide.md": "g", "docs/superpowers/specs/s.md": "s", "docs/schema.png": "p",
                  "docs/notes.txt": "n"}),
        ("liens", {"README.md": f"voir {URL1} et {URL1}\n", "notes.md": f"{URL2}\n"}),
        ("rapport", {"audit/rapport-final.md": "r"}),
    ])


class TestDocuments(unittest.TestCase):
    def test_documents_du_repo_et_captures(self):
        with tempfile.TemporaryDirectory() as t:
            repo = demo(t)
            git(repo, "tag", "v1.0")
            docs = lire_documents(repo, charger_config(repo), [])
            par = {(d.famille, d.chemin) for d in docs}
            self.assertIn(("doc", "docs/guide.md"), par)
            self.assertIn(("doc", "docs/schema.png"), par)
            self.assertNotIn(("doc", "docs/superpowers/specs/s.md"), par)
            self.assertNotIn(("doc", "docs/notes.txt"), par)
            self.assertIn(("capture", "audit/rapport-final.md"), par)
            guide = next(d for d in docs if d.chemin == "docs/guide.md")
            self.assertEqual(guide.date, "2026-01-01")
            tag = next(d for d in docs if d.famille == "livrable")
            self.assertEqual((tag.titre, tag.date), ("v1.0", "2026-01-01"))

    def test_artifacts_trouves_et_dedoublonnes(self):
        with tempfile.TemporaryDirectory() as t:
            repo = demo(t)
            d = repo / ".claude" / "tableau-de-bord"
            d.mkdir(parents=True)
            (d / "journal.json").write_text(
                f'[{{"date": "2026-05-05", "domaine": "Code", "titre": "t", "lien": "{URL1}"}},'
                f' {{"date": "2026-05-06", "domaine": "Code", "titre": "u", "lien": "{ARTIFACT}Nouveau1234abcdEF"}}]',
                encoding="utf-8")
            docs = lire_documents(repo, charger_config(repo), [])
            arts = sorted(x.url for x in docs if x.famille == "artifact")
            self.assertEqual(arts, [URL1, f"{ARTIFACT}Nouveau1234abcdEF", URL2])
            self.assertEqual(next(x for x in docs if x.url == URL1).date, "2026-01-01")
            self.assertEqual(next(x for x in docs if (x.url or "").endswith("Nouveau1234abcdEF")).date, "2026-05-06")

    def test_artifact_factice_ignore(self):
        with tempfile.TemporaryDirectory() as t:
            reels = [f"{ARTIFACT}Hn5rT28vv3kmBqDGa7LpXc",
                     f"{ARTIFACT}MQZRfWLTbGyNhKPVcDsiwa"]
            repo = repo_demo(Path(t), [("liens", {"README.md": (
                f"{ARTIFACT}XXXX {ARTIFACT}ABCDEFGHIJKLMNOPQR "
                f"{ARTIFACT}abcdefghijklmnopqr {' '.join(reels)}\n")})])
            arts = [d.url for d in lire_documents(repo, charger_config(repo), []) if d.famille == "artifact"]
            self.assertEqual(sorted(arts), sorted(reels))

    def test_artifacts_du_tableau_de_bord_exclus(self):
        with tempfile.TemporaryDirectory() as t:
            repo = demo(t)
            config = charger_config(repo)
            config.url_interne, config.url_client = URL1 + "/", URL2
            config.documents_publics = ["https://claude.ai/**"]
            arts = [d.url for d in lire_documents(repo, config, []) if d.famille == "artifact"]
            self.assertEqual(arts, [])

    def test_document_public_par_motif(self):
        with tempfile.TemporaryDirectory() as t:
            repo = demo(t)
            config = charger_config(repo)
            config.documents_publics = ["docs/schema.*", URL2]
            docs = lire_documents(repo, config, [])
            publics = {d.chemin or d.url for d in docs if d.public}
            self.assertEqual(publics, {"docs/schema.png", URL2})

    def test_motif_etoile_ne_traverse_pas_les_dossiers(self):
        with tempfile.TemporaryDirectory() as t:
            repo = repo_demo(Path(t), [("d", {"docs/a.pdf": "1", "docs/interne/b.pdf": "2"})])
            config = charger_config(repo)
            config.documents_publics = ["docs/*.pdf"]
            publics = {d.chemin for d in lire_documents(repo, config, []) if d.public}
            self.assertEqual(publics, {"docs/a.pdf"})
            config.documents_publics = ["docs/**"]
            publics = {d.chemin for d in lire_documents(repo, config, []) if d.public}
            self.assertEqual(publics, {"docs/a.pdf", "docs/interne/b.pdf"})


if __name__ == "__main__":
    unittest.main()
