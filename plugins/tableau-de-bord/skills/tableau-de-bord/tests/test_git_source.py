import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.aide import repo_demo
from tdb.config import charger_config
from tdb.git_source import IGNORES, classer, lire_commits


def git(dossier, *args):
    subprocess.run(["git", *args], cwd=dossier, check=True, capture_output=True)


class TestClasser(unittest.TestCase):
    def setUp(self):
        with tempfile.TemporaryDirectory() as t:
            self.regles = charger_config(Path(t)).regles

    def test_classe_par_majorite(self):
        self.assertEqual(classer(["src/a.py", "src/b.py", "README.md"], self.regles), "Code")

    def test_egalite_donne_la_regle_la_plus_haute(self):
        self.assertEqual(
            classer(["docs/superpowers/specs/x.md", "src/a.py"], self.regles), "Spécifications")

    def test_liste_vide(self):
        self.assertEqual(classer([], self.regles), "Organisation")


class TestLireCommits(unittest.TestCase):
    def test_ignore_les_commits_du_tableau_de_bord(self):
        with tempfile.TemporaryDirectory() as t:
            repo = repo_demo(Path(t), [
                ("code", {"src/a.py": "1"}),
                ("tdb seul", {IGNORES[0] + "page.html": "x"}),
                ("mixte", {IGNORES[0] + "page.html": "y", "src/b.py": "2"}),
            ])
            commits = lire_commits(repo, None)
            self.assertEqual([c.sujet for c in commits], ["mixte", "code"])
            self.assertEqual(commits[0].fichiers, [IGNORES[0] + "page.html", "src/b.py"])
            self.assertEqual(commits[0].date, "2026-01-01")
            self.assertFalse(commits[0].merge)

    def test_merge_compte_une_seule_fois(self):
        with tempfile.TemporaryDirectory() as t:
            repo = repo_demo(Path(t), [("base", {"a.py": "1"})])
            base = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=repo,
                                  check=True, capture_output=True, text=True).stdout.strip()
            git(repo, "checkout", "-q", "-b", "feat")
            (repo / "b.py").write_text("b")
            git(repo, "add", "-A")
            git(repo, "commit", "-q", "-m", "feat 1")
            (repo / "c.py").write_text("c")
            git(repo, "add", "-A")
            git(repo, "commit", "-q", "-m", "feat 2")
            git(repo, "checkout", "-q", base)
            git(repo, "merge", "-q", "--no-ff", "-m", "merge feat", "feat")
            commits = lire_commits(repo, None)
            self.assertEqual([c.sujet for c in commits], ["merge feat", "base"])
            self.assertTrue(commits[0].merge)
            self.assertEqual(sorted(commits[0].fichiers), ["b.py", "c.py"])

    def test_noms_accentues(self):
        with tempfile.TemporaryDirectory() as t:
            repo = repo_demo(Path(t), [
                ("doc", {"docs/spécification é.md": "1"}),
                ("tdb", {IGNORES[0] + "é.html": "x"}),
            ])
            commits = lire_commits(repo, None)
            self.assertEqual([c.sujet for c in commits], ["doc"])
            self.assertEqual(commits[0].fichiers, ["docs/spécification é.md"])
            regles = charger_config(repo).regles
            self.assertEqual(classer(commits[0].fichiers, regles), "Documentation")

    def test_repo_sans_commit(self):
        with tempfile.TemporaryDirectory() as t:
            git(Path(t), "init", "-q")
            self.assertEqual(lire_commits(Path(t), None), [])

    def test_depuis_filtre_les_dates(self):
        with tempfile.TemporaryDirectory() as t:
            repo = repo_demo(Path(t), [("un", {"a.py": "1"}), ("deux", {"b.py": "2"})])
            self.assertEqual(len(lire_commits(repo, "2026-01-01")), 2)
            self.assertEqual(lire_commits(repo, "2026-01-02"), [])


if __name__ == "__main__":
    unittest.main()
