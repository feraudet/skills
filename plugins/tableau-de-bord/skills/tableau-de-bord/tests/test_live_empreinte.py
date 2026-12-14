import copy
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import yaml

from tests.aide import SCRIPTS, repo_demo, ARTIFACT
import generer
from tdb.config import charger_config
from tdb.empreinte import empreinte_live

A_PUBLIER = SCRIPTS / "a-publier.sh"
SANS_ENV = {"TDB_CONFIG": "", "TDB_SORTIE": ""}
MAINTENANT = "2026-10-09 10:00"


def gh_absent(*args, **kwargs):
    raise FileNotFoundError("gh")


def bloc_live(**plus) -> dict:
    return {"titre": "Compta live", "url": f"{ARTIFACT}abc",
            "sources": [{"id": "soc", "titre": "Société", "connecteur": "compta",
                         "outil": "get_company", "args": {"company_id": 1}}],
            "indicateurs": [{"titre": "Société", "source": "soc", "champ": "name", "format": "texte"}],
            **plus}


class TestLiveEmpreinte(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        patch = mock.patch.dict(os.environ, SANS_ENV)
        patch.start()
        self.addCleanup(patch.stop)

    def repo(self, live: dict | None, nom="p", **config) -> Path:
        fichiers = {"a.txt": "a"}
        brut = {**config, **({"live": live} if live is not None else {})}
        if brut:
            fichiers[".claude/tableau-de-bord.yaml"] = yaml.safe_dump(brut, allow_unicode=True)
        return repo_demo(Path(self.tmp.name) / nom, [("init", fichiers)])

    def ecrire_live(self, repo: Path, live: dict) -> None:
        (repo / ".claude" / "tableau-de-bord.yaml").write_text(
            yaml.safe_dump({"live": live}, allow_unicode=True), encoding="utf-8")

    def generer(self, repo: Path) -> Path:
        self.assertEqual(generer.generer(repo, executer=gh_absent, maintenant=MAINTENANT), 0)
        return repo / ".claude" / "tableau-de-bord"

    def a_publier(self, repo: Path, *args: str) -> int:
        return subprocess.run(["bash", str(A_PUBLIER), *args, "live"], cwd=repo,
                              capture_output=True, text=True).returncode

    def test_empreinte_ignore_url(self):
        a = bloc_live(url=f"{ARTIFACT}un")
        b = bloc_live(url=f"{ARTIFACT}deux")
        self.assertEqual(empreinte_live(a), empreinte_live(b))
        self.assertEqual(empreinte_live(a), empreinte_live({k: v for k, v in a.items() if k != "url"}))

    def test_empreinte_change_avec_args(self):
        a = bloc_live()
        b = copy.deepcopy(a)
        b["sources"][0]["args"]["company_id"] = 2
        self.assertNotEqual(empreinte_live(a), empreinte_live(b))

    def test_generer_ecrit_genere_live(self):
        repo = self.repo(bloc_live())
        sortie = self.generer(repo)
        attendu = empreinte_live(charger_config(repo).live)
        self.assertEqual((sortie / ".genere-live").read_text(encoding="utf-8").strip(), attendu)

    def test_genere_live_ecrit_meme_sans_vue_client(self):
        repo = self.repo(bloc_live(), vue_client=False)
        self.assertTrue((self.generer(repo) / ".genere-live").exists())

    def test_sans_live_rien_ne_change(self):
        repo = self.repo(None, vue_client=True)
        sortie = self.generer(repo)
        premiere = ((sortie / "interne.html").read_text(encoding="utf-8"),
                    (sortie / ".genere-interne").read_text(encoding="utf-8"),
                    sorted(p.name for p in sortie.iterdir()))
        self.generer(repo)
        seconde = ((sortie / "interne.html").read_text(encoding="utf-8"),
                   (sortie / ".genere-interne").read_text(encoding="utf-8"),
                   sorted(p.name for p in sortie.iterdir()))
        self.assertEqual(premiere, seconde)
        self.assertNotIn(".genere-live", seconde[2])
        self.assertEqual(seconde[2], [".genere-client", ".genere-interne", "client.html", "interne.html"])

    def test_retrait_du_bloc_efface_genere_live_et_garde_publie(self):
        repo = self.repo(bloc_live())
        sortie = self.generer(repo)
        (sortie / ".publie-live").write_text("x\n", encoding="utf-8")
        (repo / ".claude" / "tableau-de-bord.yaml").write_text("vue_client: true\n", encoding="utf-8")
        self.generer(repo)
        self.assertFalse((sortie / ".genere-live").exists())
        self.assertTrue((sortie / ".publie-live").exists())

    def test_a_publier_live(self):
        repo = self.repo(bloc_live())
        self.generer(repo)
        self.assertEqual(self.a_publier(repo), 0)
        self.assertEqual(self.a_publier(repo, "--marquer"), 0)
        self.assertEqual(self.a_publier(repo), 1)
        modifie = bloc_live()
        modifie["sources"][0]["args"]["company_id"] = 2
        self.ecrire_live(repo, modifie)
        self.generer(repo)
        self.assertEqual(self.a_publier(repo), 0)

    def test_marquer_live_refuse_sans_genere_live(self):
        repo = self.repo(bloc_live())
        sortie = self.generer(repo)
        (sortie / ".genere-live").unlink()
        self.assertEqual(self.a_publier(repo, "--marquer"), 1)
        self.assertFalse((sortie / ".publie-live").exists())

    def test_a_publier_live_ignore_vue_client_desactivee(self):
        repo = self.repo(bloc_live(), vue_client=False)
        self.generer(repo)
        self.assertEqual(self.a_publier(repo), 0)


if __name__ == "__main__":
    unittest.main()
