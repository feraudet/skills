import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.aide import repo_demo
from tdb.config import charger_config
from tdb.fil import construire_fil, lire_journal
from tdb.git_source import Commit
from tdb.github import PR

JOURNAL_PY = Path(__file__).resolve().parent.parent / "scripts" / "journal.py"


def config(**champs):
    with tempfile.TemporaryDirectory() as t:
        c = charger_config(Path(t))
    for k, v in champs.items():
        setattr(c, k, v)
    return c


def pr(numero, titre="Ajouter la facture", date="2026-02-01"):
    return PR(numero, titre, "", "merged", date, f"https://github.com/o/r/pull/{numero}", None, "feat")


class TestFil(unittest.TestCase):
    def test_pr_remplace_son_merge(self):
        commits = [
            Commit("a" * 40, "2026-02-01", "Merge pull request #7 from o/feat", ["src/a.py"], True),
            Commit("b" * 40, "2026-01-31", "autre", ["tests/t.py"], False),
        ]
        fil = construire_fil(commits, [pr(7)], [], config(), "https://github.com/o/r")
        self.assertEqual([(a.source, a.domaine) for a in fil], [("pr", "Code"), ("commit", "Tests")])
        self.assertEqual(fil[0].lien, "https://github.com/o/r/pull/7")
        self.assertEqual(fil[1].lien, "https://github.com/o/r/commit/" + "b" * 40)

    def test_pr_sans_merge_connu_va_en_livraison(self):
        fil = construire_fil([], [pr(9)], [], config(), None)
        self.assertEqual(fil[0].domaine, "Livraison")
        suffixe = Commit("c" * 40, "2026-02-01", "Ajouter la facture (#9)", ["docs/x.md"], False)
        fil = construire_fil([suffixe], [pr(9)], [], config(), None)
        self.assertEqual([(a.source, a.domaine) for a in fil], [("pr", "Documentation")])

    def test_journal_remplace_un_commit_proche(self):
        commits = [Commit("a" * 40, "2026-02-01", "Rapport: audit sécurité terminé!", ["x.md"], False),
                   Commit("b" * 40, "2026-02-02", "Rapport audit sécurité terminé", ["x.md"], False)]
        journal = [{"date": "2026-02-01", "domaine": "Organisation", "titre": "Audit sécurité terminé",
                    "lien": "https://exemple.org/audit"}]
        fil = construire_fil(commits, [], journal, config(), None)
        self.assertEqual([(a.source, a.date) for a in fil], [("commit", "2026-02-02"), ("journal", "2026-02-01")])
        self.assertEqual(fil[1].lien, "https://exemple.org/audit")

    def test_public_par_domaine_et_par_entree(self):
        commits = [Commit("a" * 40, "2026-02-03", "code", ["src/a.py"], False),
                   Commit("b" * 40, "2026-02-02", "tests", ["tests/a.py"], False)]
        journal = [{"date": "2026-02-01", "domaine": "Tests", "titre": "Recette client", "public": True},
                   {"date": "2026-01-01", "domaine": "Tests", "titre": "Interne"}]
        fil = construire_fil(commits, [], journal, config(domaines_publics={"Code"}), None)
        self.assertEqual([a.public for a in fil], [True, False, True, False])
        self.assertEqual([a.date for a in fil], sorted((a.date for a in fil), reverse=True))

    def test_public_textuel_n_est_pas_public(self):
        journal = [{"date": "2026-02-01", "domaine": "Tests", "titre": "x", "public": "false"}]
        self.assertFalse(construire_fil([], [], journal, config(), None)[0].public)

    def test_journal_ignore_les_entrees_malformees(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t) / ".claude" / "tableau-de-bord"
            d.mkdir(parents=True)
            f = d / "journal.json"
            valide = {"date": "2026-01-01", "domaine": "Code", "titre": "ok"}
            f.write_text(json.dumps([valide, {"titre": "sans date"}, "texte"]), encoding="utf-8")
            self.assertEqual(lire_journal(Path(t)), [valide])
            f.write_text("pas du json", encoding="utf-8")
            self.assertEqual(lire_journal(Path(t)), [])
            f.write_text('{"a": 1}', encoding="utf-8")
            self.assertEqual(lire_journal(Path(t)), [])

    def test_lire_journal_ecarte_date_et_lien_douteux(self):
        with tempfile.TemporaryDirectory() as t:
            fichier = Path(t) / ".claude/tableau-de-bord/journal.json"
            fichier.parent.mkdir(parents=True)
            fichier.write_text(json.dumps([
                {"date": "<b>-<i>-<u>", "domaine": "Code", "titre": "a"},
                {"date": "2026-01-02", "domaine": "Code", "titre": "b", "lien": "javascript:alert(1)"},
                {"date": "2026-01-03", "domaine": "Code", "titre": "c", "lien": "https://x.y/z"},
            ]), encoding="utf-8")
            entrees = lire_journal(Path(t))
        self.assertEqual([(e["titre"], e.get("lien")) for e in entrees],
                         [("b", None), ("c", "https://x.y/z")])

    def test_lire_journal(self):
        with tempfile.TemporaryDirectory() as t:
            self.assertEqual(lire_journal(Path(t)), [])
            d = Path(t) / ".claude" / "tableau-de-bord"
            d.mkdir(parents=True)
            (d / "journal.json").write_text('[{"date": "2026-01-01", "domaine": "Code", "titre": "x"}]', encoding="utf-8")
            self.assertEqual(lire_journal(Path(t)), [{"date": "2026-01-01", "domaine": "Code", "titre": "x"}])


class TestJournalCli(unittest.TestCase):
    def test_journal_refuse_un_domaine_inconnu(self):
        with tempfile.TemporaryDirectory() as t:
            repo = repo_demo(Path(t), [("base", {"a.py": "1"})])
            res = subprocess.run([sys.executable, str(JOURNAL_PY), "Inconnu", "Titre"], cwd=repo,
                                 capture_output=True, text=True)
            self.assertEqual(res.returncode, 2)
            self.assertIn("Inconnu", res.stderr + res.stdout)
            self.assertIn("Spécifications, Code, Tests", res.stderr + res.stdout)

    def test_journal_ajoute_sans_doublon(self):
        with tempfile.TemporaryDirectory() as t:
            repo = repo_demo(Path(t), [("base", {"a.py": "1", ".claude/tableau-de-bord.yaml": "vue_client: true\n"})])
            for _ in range(2):
                res = subprocess.run([sys.executable, str(JOURNAL_PY), "Code", "Fait", "--date",
                                      "2026-03-04", "--public"], cwd=repo, capture_output=True, text=True)
                self.assertEqual(res.returncode, 0, res.stderr)
            entrees = json.loads((repo / ".claude/tableau-de-bord/journal.json").read_text(encoding="utf-8"))
            self.assertEqual(entrees, [{"date": "2026-03-04", "domaine": "Code", "titre": "Fait",
                                        "lien": None, "public": True}])

    def test_journal_public_sans_vue_client_refuse(self):
        # Revue de sécurité du 2026-10-10 : une entrée marquée publique sans vue client
        # partirait chez le client, sans relecture, le jour où la vue client revient.
        with tempfile.TemporaryDirectory() as t:
            repo = repo_demo(Path(t), [("base", {"a.py": "1"})])
            (repo / ".claude").mkdir()
            (repo / ".claude/tableau-de-bord.yaml").write_text("vue_client: false\n", encoding="utf-8")
            res = subprocess.run([sys.executable, str(JOURNAL_PY), "Code", "Fait", "--date", "2026-03-04",
                                  "--public"], cwd=repo, capture_output=True, text=True)
            self.assertEqual(res.returncode, 2)
            self.assertIn("vue_client: false", res.stderr)
            self.assertFalse((repo / ".claude/tableau-de-bord/journal.json").exists())

    def test_journal_refuse_une_date_ou_un_lien_douteux(self):
        with tempfile.TemporaryDirectory() as t:
            repo = repo_demo(Path(t), [("base", {"a.py": "1"})])
            for args in (["--date", "<b>-<i>-<u>"], ["--date", "2026-3-4"],
                         ["javascript:alert(1)", "--date", "2026-03-04"]):
                res = subprocess.run([sys.executable, str(JOURNAL_PY), "Code", "Fait", *args],
                                     cwd=repo, capture_output=True, text=True)
                self.assertEqual(res.returncode, 2, args)
            self.assertFalse((repo / ".claude/tableau-de-bord/journal.json").exists())

    def test_journal_ecriture_ratee_garde_l_ancien(self):
        import os
        from unittest import mock
        import journal
        with tempfile.TemporaryDirectory() as t:
            repo = repo_demo(Path(t), [("base", {"a.py": "1"})])
            fichier = repo / ".claude/tableau-de-bord/journal.json"
            fichier.parent.mkdir(parents=True)
            ancien = '[{"date": "2026-01-01", "domaine": "Code", "titre": "x"}]\n'
            fichier.write_text(ancien, encoding="utf-8")
            cwd = os.getcwd()
            os.chdir(repo)
            try:
                with mock.patch("journal.os.replace", side_effect=OSError("disque plein")), \
                        self.assertRaises(OSError):
                    journal.main(["Code", "Fait", "--date", "2026-03-04"])
            finally:
                os.chdir(cwd)
            self.assertEqual(fichier.read_text(encoding="utf-8"), ancien)
            self.assertEqual(sorted(p.name for p in fichier.parent.iterdir()), ["journal.json"])

    def test_journal_accepte_points_ouverts(self):
        with tempfile.TemporaryDirectory() as t:
            repo = repo_demo(Path(t), [("base", {"a.py": "1"})])
            res = subprocess.run([sys.executable, str(JOURNAL_PY), "points-ouverts", "Choisir l'hébergeur",
                                  "--date", "2026-03-04"], cwd=repo, capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stderr)
            entrees = json.loads((repo / ".claude/tableau-de-bord/journal.json").read_text(encoding="utf-8"))
            self.assertEqual(entrees[0]["domaine"], "points-ouverts")

    def test_journal_garde_les_entrees_brutes(self):
        with tempfile.TemporaryDirectory() as t:
            repo = repo_demo(Path(t), [("base", {"a.py": "1"})])
            fichier = repo / ".claude/tableau-de-bord/journal.json"
            fichier.parent.mkdir(parents=True)
            brutes = [{"date": "2026-01-01", "domaine": "Code", "titre": "x", "auteur": "Alice"},
                      {"note": "entrée à compléter"}, "texte libre"]
            fichier.write_text(json.dumps(brutes, ensure_ascii=False), encoding="utf-8")
            res = subprocess.run([sys.executable, str(JOURNAL_PY), "Code", "Fait", "--date", "2026-03-04"],
                                 cwd=repo, capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stderr)
            entrees = json.loads(fichier.read_text(encoding="utf-8"))
            self.assertEqual(entrees[:3], brutes)
            self.assertEqual(entrees[3]["titre"], "Fait")

    def test_journal_illisible_pas_ecrase(self):
        with tempfile.TemporaryDirectory() as t:
            repo = repo_demo(Path(t), [("base", {"a.py": "1"})])
            fichier = repo / ".claude/tableau-de-bord/journal.json"
            fichier.parent.mkdir(parents=True)
            fichier.write_text("[ pas du json", encoding="utf-8")
            res = subprocess.run([sys.executable, str(JOURNAL_PY), "Code", "Fait"], cwd=repo,
                                 capture_output=True, text=True)
            self.assertEqual(res.returncode, 2)
            self.assertEqual(fichier.read_text(encoding="utf-8"), "[ pas du json")

    def test_journal_depuis_un_sous_dossier(self):
        with tempfile.TemporaryDirectory() as t:
            repo = repo_demo(Path(t), [("base", {"src/a.py": "1"})])
            res = subprocess.run([sys.executable, str(JOURNAL_PY), "Code", "Fait", "--date", "2026-03-04"],
                                 cwd=repo / "src", capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertTrue((repo / ".claude/tableau-de-bord/journal.json").exists())
            self.assertFalse((repo / "src/.claude").exists())


if __name__ == "__main__":
    unittest.main()
