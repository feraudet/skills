import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

from tests.aide import GIT_ISOLE, SCRIPTS, repo_demo, ARTIFACT
import generer
import installer
from tdb.config import DOMAINES_DEFAUT, charger_config

SKILL = SCRIPTS.parent
INSTALLER = SCRIPTS / "installer.py"
COMMANDE_STOP = "sh ~/.claude/skills/tableau-de-bord/hooks/fin-de-tour.sh"
HOOK_TRACE = "#!/bin/sh\necho passe >> \"$(git rev-parse --show-toplevel)/trace.txt\"\n"


def ecrire_json(fichier: Path, donnees) -> bytes:
    fichier.parent.mkdir(parents=True, exist_ok=True)
    fichier.write_text(json.dumps(donnees, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return fichier.read_bytes()


def commandes_stop(settings: dict) -> list[str]:
    return [h.get("command") for groupe in settings.get("hooks", {}).get("Stop", [])
            for h in groupe.get("hooks", [])]


class TestInstaller(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        # Git isolé de la config de l'utilisateur, hooks lancés depuis l'arbre de travail.
        # CDPATH : un `cd` relatif ne doit rien écrire sur stdout dans les hooks.
        patch = mock.patch.dict(os.environ, {**GIT_ISOLE, "TDB_SKILL": str(SKILL), "CDPATH": ".:~/",
                                             "TDB_CONFIG": "", "TDB_SORTIE": ""})
        patch.start()
        self.addCleanup(patch.stop)
        self.repo = repo_demo(Path(self.tmp.name) / "projet", [("init", {"a.txt": "a"})])
        self.hooks = self.repo / ".git" / "hooks"
        self.settings = self.repo / ".claude" / "settings.json"

    def lancer(self, action: str, verifier: bool = True) -> subprocess.CompletedProcess:
        res = subprocess.run(["python3", str(INSTALLER), action, str(self.repo)],
                             capture_output=True, text=True)
        if verifier:
            self.assertEqual(res.returncode, 0, res.stderr)
        return res

    def commit(self, fichier: str) -> None:
        (self.repo / fichier).write_text(fichier, encoding="utf-8")
        subprocess.run(["git", "add", fichier], cwd=self.repo, check=True, capture_output=True)
        subprocess.run(["git", "commit", "-q", "-m", f"ajout {fichier}"], cwd=self.repo,
                       check=True, capture_output=True)

    def attendre(self, fichier: Path, delai: float = 20) -> bool:
        fin = time.time() + delai
        while time.time() < fin:
            if fichier.exists():
                return True
            time.sleep(0.1)
        return False

    def test_fichiers_du_projet(self):
        res = self.lancer("installer")
        dossier = self.repo / ".claude" / "tableau-de-bord"
        self.assertEqual(json.loads((dossier / "journal.json").read_text(encoding="utf-8")), [])
        self.assertEqual((dossier / ".gitignore").read_text(encoding="utf-8").split(),
                         ["*.html", ".genere-*", ".publie-*", "erreurs.log", ".bloque-client", ".installe.json",
                          ".echec-generation", ".avertit-client", ".signale-*", ".pause"])
        config = charger_config(self.repo)
        self.assertEqual(config.nom, "projet")
        self.assertEqual(config.domaines_publics, set())
        self.assertIsNone(config.url_interne)
        self.assertIn("tableau-de-bord.yaml", res.stdout)

        # Un yaml existant n'est pas touché.
        yaml_projet = self.repo / ".claude" / "tableau-de-bord.yaml"
        yaml_projet.write_text("nom: Mon projet\n", encoding="utf-8")
        self.lancer("installer")
        self.assertEqual(yaml_projet.read_text(encoding="utf-8"), "nom: Mon projet\n")

        res = self.lancer("retirer")
        self.assertTrue(yaml_projet.exists())
        self.assertTrue((dossier / "journal.json").exists())
        self.assertFalse((dossier / ".installe.json").exists())
        self.assertIn("journal.json", res.stdout)

    def test_refuse_les_reglages_globaux(self):
        maison = repo_demo(Path(self.tmp.name) / "maison", [("init", {"a.txt": "a"})])
        globaux = ecrire_json(maison / ".claude" / "settings.json", {"model": "opus"})
        with mock.patch.dict(os.environ, {"HOME": str(maison)}):
            res = subprocess.run(["python3", str(INSTALLER), "installer", str(maison)],
                                 capture_output=True, text=True)
        self.assertEqual(res.returncode, 1)
        self.assertIn("réglages globaux", res.stderr)
        self.assertEqual((maison / ".claude" / "settings.json").read_bytes(), globaux)
        self.assertFalse((maison / ".git" / "hooks" / "post-commit").exists())
        self.assertFalse((maison / ".claude" / "tableau-de-bord.yaml").exists())

    def test_gitignore_existant_complete(self):
        gitignore = self.repo / ".claude" / "tableau-de-bord" / ".gitignore"
        gitignore.parent.mkdir(parents=True)
        gitignore.write_text("brouillons/\n*.html\n", encoding="utf-8")
        self.lancer("installer")
        self.lancer("installer")
        self.assertEqual(gitignore.read_text(encoding="utf-8").split(),
                         ["brouillons/", "*.html", ".genere-*", ".publie-*", "erreurs.log", ".bloque-client",
                          ".installe.json", ".echec-generation", ".avertit-client", ".signale-*", ".pause"])

    def test_retirer_remet_un_ancien_hook_isole(self):
        ancien = self.hooks / "post-commit.avant-tdb"
        ancien.write_text(HOOK_TRACE, encoding="utf-8")
        self.lancer("retirer")
        self.assertEqual((self.hooks / "post-commit").read_text(encoding="utf-8"), HOOK_TRACE)
        self.assertFalse(ancien.exists())


    def test_installer_ne_pose_aucun_hook(self):
        res = self.lancer("installer")
        self.assertFalse((self.hooks / "post-commit").exists())
        self.assertFalse(self.settings.exists())
        self.assertIn("/tdb", res.stdout)

    def test_installer_laisse_le_hook_d_un_autre_outil(self):
        hook = self.hooks / "post-commit"
        hook.write_text(HOOK_TRACE, encoding="utf-8")
        self.lancer("installer")
        self.assertEqual(hook.read_text(encoding="utf-8"), HOOK_TRACE)
        self.assertFalse((self.hooks / "post-commit.avant-tdb").exists())

    def ancienne_installation(self) -> bytes:
        """Hooks posés par une version d'avant le 17/11/2026, avec un hook d'un autre outil gardé."""
        (self.hooks / "post-commit").write_text("#!/bin/sh\n# tableau-de-bord\n", encoding="utf-8")
        (self.hooks / "post-commit.avant-tdb").write_text(HOOK_TRACE, encoding="utf-8")
        autre = {"hooks": [{"type": "command", "command": "echo autre"}]}
        ecrire_json(self.settings, {"hooks": {"Stop": [autre, {"hooks": [{"type": "command",
                                                                         "command": COMMANDE_STOP}]}]}})
        ecrire_json(self.repo / ".claude" / "tableau-de-bord" / ".installe.json",
                    {"hook": str(self.hooks / "post-commit")})
        return json.dumps({"hooks": {"Stop": [autre]}})

    def test_installer_retire_les_hooks_d_une_ancienne_installation(self):
        attendu = self.ancienne_installation()
        self.lancer("installer")
        self.assertEqual((self.hooks / "post-commit").read_text(encoding="utf-8"), HOOK_TRACE)
        self.assertFalse((self.hooks / "post-commit.avant-tdb").exists())
        self.assertEqual(json.dumps(json.loads(self.settings.read_text(encoding="utf-8"))), attendu)

    def test_retirer_une_ancienne_installation(self):
        attendu = self.ancienne_installation()
        self.lancer("retirer")
        self.assertEqual((self.hooks / "post-commit").read_text(encoding="utf-8"), HOOK_TRACE)
        self.assertEqual(json.dumps(json.loads(self.settings.read_text(encoding="utf-8"))), attendu)


class TestFinDeTour(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        patch = mock.patch.dict(os.environ, {**GIT_ISOLE, "TDB_SKILL": str(SKILL),
                                             "TDB_CONFIG": "", "TDB_SORTIE": ""})
        patch.start()
        self.addCleanup(patch.stop)
        self.repo = repo_demo(Path(self.tmp.name) / "projet", [("init", {"a.txt": "a"})])
        self.sortie = self.repo / ".claude" / "tableau-de-bord"
        self.sortie.mkdir(parents=True)
        (self.sortie / ".genere-interne").write_text("abc\n", encoding="utf-8")
        self.yaml = self.repo / ".claude" / "tableau-de-bord.yaml"

    def test_pause_bascule(self):
        pause = SCRIPTS / "pause.sh"
        etat = lambda *a: subprocess.run(["sh", str(pause), *a], cwd=self.repo, capture_output=True,
                                         text=True, check=True).stdout.strip()
        self.assertEqual(etat("etat"), "actif")
        self.assertEqual(etat(), "en pause")
        self.assertTrue((self.sortie / ".pause").exists())
        self.assertEqual(etat("etat"), "en pause")
        self.assertEqual(etat(), "actif")
        self.assertFalse((self.sortie / ".pause").exists())

    def test_pause_ignoree_par_git(self):
        # Projet installé avant la pause : son .gitignore ne connaît pas .pause.
        (self.sortie / ".gitignore").write_text("*.html\n", encoding="utf-8")
        for _ in range(2):
            subprocess.run(["sh", str(SCRIPTS / "pause.sh"), "on"], cwd=self.repo, check=True,
                           capture_output=True)
        self.assertEqual((self.sortie / ".gitignore").read_text(encoding="utf-8").split(), ["*.html", ".pause"])
        res = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all"], cwd=self.repo,
                             capture_output=True, text=True, check=True)
        self.assertNotIn(".pause", res.stdout)

    BLOC_LIVE = (
        f"live:\n  titre: Trésorerie\n  url: {ARTIFACT}LiveLiveLiveLive01\n"
        "  sources:\n    - id: solde\n      titre: Solde\n      connecteur: Compta\n"
        "      outil: get_context\n      args: {company_id: 4242}\n"
        "  indicateurs:\n    - titre: Solde\n      source: solde\n      champ: balance\n"
        "      format: euros\n")

    def gh_absent(self, *args, **kwargs):
        raise FileNotFoundError("gh")

    def test_sans_live_la_page_n_a_pas_de_cle_live(self):
        generer.generer(self.repo, executer=self.gh_absent, maintenant="2026-10-09 10:00")
        interne = (self.sortie / "interne.html").read_text(encoding="utf-8")
        self.assertNotIn('"live":', interne)

    def test_client_sans_live(self):
        domaines = "\n".join(f"  - {d}" for d in DOMAINES_DEFAUT)
        self.yaml.write_text(f"vue_client: true\ndomaines_publics:\n{domaines}\n" + self.BLOC_LIVE,
                             encoding="utf-8")
        generer.generer(self.repo, executer=self.gh_absent, maintenant="2026-10-09 10:00")
        client = (self.sortie / "client.html").read_text(encoding="utf-8")
        for interdit in ("LiveLiveLiveLive01", "Compta", "get_context", "company_id"):
            self.assertNotIn(interdit, client)


if __name__ == "__main__":
    unittest.main()
