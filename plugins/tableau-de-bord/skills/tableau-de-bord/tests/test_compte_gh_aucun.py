"""compte_gh: false (réponse « aucun » à l'init) : PR et CI sautées, sans appel à gh ni avertissement.

Cas d'usage : un tableau de bord de gestion, sans rien de lié au code.
"""
import json
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.aide import repo_demo
import generer


def donnees(html: str) -> dict:
    m = re.search(r'<script id="donnees" type="application/json">(.*?)</script>', html, re.S)
    return json.loads(m.group(1))


class TestCompteGhAucun(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.tmp.cleanup()

    def generer(self, ligne_compte: str):
        repo = repo_demo(Path(self.tmp.name) / "p", [("init", {"a.txt": "a"})])
        subprocess.run(["git", "remote", "add", "origin", "https://github.com/Exemple/depot.git"], cwd=repo, check=True)
        cfg = repo / ".claude" / "tableau-de-bord.yaml"
        cfg.parent.mkdir(parents=True, exist_ok=True)
        cfg.write_text(f"nom: Demo\n{ligne_compte}\n", encoding="utf-8")
        appels = []

        def executer(cmd, **kw):
            appels.append(cmd)
            return subprocess.CompletedProcess(cmd, 1, "", "GraphQL: Could not resolve to a Repository")
        self.assertEqual(generer.generer(repo, executer=executer, maintenant="2026-10-18 10:00"), 0)
        html = (repo / ".claude" / "tableau-de-bord" / "interne.html").read_text(encoding="utf-8")
        return appels, donnees(html)

    def test_false_saute_les_pr_sans_avertissement(self):
        appels, d = self.generer("compte_gh: false")
        self.assertFalse([c for c in appels if c and c[0] == "gh"])
        self.assertFalse([a for a in d["reperes"]["avertissements"] if a.startswith("PR non lues")])

    def test_null_garde_le_compte_par_defaut(self):
        # Sans réglage, gh est appelé avec le compte actif (comportement existant).
        appels, d = self.generer("compte_gh: null")
        self.assertTrue([c for c in appels if c and c[0] == "gh"])
