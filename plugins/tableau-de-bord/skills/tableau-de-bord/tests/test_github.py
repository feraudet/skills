import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from tests.aide import repo_demo  # noqa: F401  (ajoute scripts/ au sys.path)
from tdb.github import PR, lire_prs

SORTIE = json.dumps([
    {"number": 12, "title": "Ajoute X", "body": "corps", "state": "MERGED",
     "mergedAt": "2026-03-04T10:00:00Z", "createdAt": "2026-03-01T08:00:00Z",
     "url": "https://github.com/o/r/pull/12", "headRefName": "feat/x",
     "statusCheckRollup": [{"status": "COMPLETED", "conclusion": "SUCCESS"},
                           {"state": "SUCCESS"}]},
    {"number": 13, "title": "Corrige Y", "body": "", "state": "OPEN",
     "mergedAt": None, "createdAt": "2026-03-05T09:00:00Z",
     "url": "https://github.com/o/r/pull/13", "headRefName": "fix/y",
     "statusCheckRollup": [{"status": "COMPLETED", "conclusion": "FAILURE"},
                           {"status": "IN_PROGRESS", "conclusion": ""}]},
])


def faux(retour=0, stdout="", stderr="", leve=None, appels=None):
    def executer(cmd, **kw):
        if appels is not None:
            appels.append((cmd, kw))
        if leve:
            raise leve
        return subprocess.CompletedProcess(cmd, retour, stdout, stderr)
    return executer


class TestLirePrs(unittest.TestCase):
    def setUp(self):
        self.racine = Path(tempfile.mkdtemp())

    def test_deux_prs(self):
        appels = []
        prs, avert = lire_prs(self.racine, None, faux(stdout=SORTIE, appels=appels))
        self.assertIsNone(avert)
        self.assertEqual([p.numero for p in prs], [12, 13])
        self.assertEqual(prs[0], PR(12, "Ajoute X", "corps", "merged", "2026-03-04",
                                    "https://github.com/o/r/pull/12", "ok", "feat/x"))
        self.assertEqual((prs[1].etat, prs[1].date, prs[1].ci), ("open", "2026-03-05", "échec"))
        self.assertEqual(appels[0][1]["cwd"], self.racine)

    def test_ci_en_cours_et_absente(self):
        brut = json.loads(SORTIE)
        brut[0]["statusCheckRollup"] = [{"status": "QUEUED", "conclusion": ""}]
        brut[1]["statusCheckRollup"] = []
        prs, _ = lire_prs(self.racine, None, faux(stdout=json.dumps(brut)))
        self.assertEqual((prs[0].ci, prs[1].ci), ("en cours", None))

    def test_gh_absent(self):
        self.assertEqual(lire_prs(self.racine, None, faux(leve=FileNotFoundError())),
                         ([], "PR non lues : gh absent"))

    def test_code_retour_1(self):
        prs, avert = lire_prs(self.racine, None, faux(retour=1, stderr="no git remotes found"))
        self.assertEqual(prs, [])
        self.assertTrue(avert)

    def test_compte_gh_passe_le_jeton(self):
        appels = []
        def executer(cmd, **kw):
            appels.append((cmd, kw))
            if cmd[:3] == ["gh", "auth", "token"]:
                return subprocess.CompletedProcess(cmd, 0, "secret\n", "")
            return subprocess.CompletedProcess(cmd, 0, "[]", "")
        prs, avert = lire_prs(self.racine, "alice", executer)
        self.assertEqual((prs, avert), ([], None))
        self.assertEqual(appels[0][0], ["gh", "auth", "token", "--user", "alice"])
        self.assertEqual(appels[1][1]["env"]["GH_TOKEN"], "secret")

    def test_compte_gh_indisponible(self):
        self.assertEqual(lire_prs(self.racine, "nul", faux(retour=1)),
                         ([], "PR non lues : compte gh nul indisponible"))


    def test_timeout(self):
        appels = []
        prs, avert = lire_prs(self.racine, None, faux(stdout="[]", appels=appels))
        self.assertEqual(appels[0][1]["timeout"], 30)
        leve = subprocess.TimeoutExpired(["gh"], 30)
        self.assertEqual(lire_prs(self.racine, None, faux(leve=leve)),
                         ([], "PR non lues : gh ne répond pas"))
        self.assertEqual(lire_prs(self.racine, "alice", faux(leve=leve)),
                         ([], "PR non lues : gh ne répond pas"))

    def test_jeton_avec_timeout(self):
        appels = []
        lire_prs(self.racine, "alice", faux(retour=1, appels=appels))
        self.assertEqual(appels[0][1]["timeout"], 30)

    def test_element_json_qui_n_est_pas_un_objet(self):
        for sortie in ('["texte"]', "[[1, 2]]", "[3]"):
            with self.subTest(sortie=sortie):
                self.assertEqual(lire_prs(self.racine, None, faux(stdout=sortie)),
                                 ([], "PR non lues : sortie de gh illisible"))


if __name__ == "__main__":
    unittest.main()
