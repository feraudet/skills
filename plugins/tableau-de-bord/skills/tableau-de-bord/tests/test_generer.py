import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from unittest import mock

from tests.aide import SCRIPTS, repo_demo, ARTIFACT, DOSSIER_MAC
import generer
from tdb.empreinte import a_publier, empreinte, marquer

GENERER_PY = SCRIPTS / "generer.py"
A_PUBLIER = SCRIPTS / "a-publier.sh"
SANS_ENV = {"TDB_CONFIG": "", "TDB_SORTIE": ""}


def gh_absent(*args, **kwargs):
    raise FileNotFoundError("gh")


def faux_gh(prs: list[dict]):
    """Faux gh : `gh pr list` renvoie ces PR au format JSON de gh."""
    def executer(cmd, **kw):
        return subprocess.CompletedProcess(cmd, 0, json.dumps(prs), "")
    return executer


def donnees(html: str) -> dict:
    m = re.search(r'<script id="donnees" type="application/json">(.*?)</script>', html, re.S)
    return json.loads(m.group(1))


class TestGenerer(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        patch = mock.patch.dict(os.environ, SANS_ENV)
        patch.start()
        self.addCleanup(patch.stop)

    def test_projet_neuf_genere_sans_erreur(self):
        repo = repo_demo(Path(self.tmp.name) / "neuf", [("init", {"a.txt": "a", ".claude/tableau-de-bord.yaml": "vue_client: true\n"})])
        code = generer.generer(repo, executer=gh_absent, maintenant="2026-10-09 10:00")
        self.assertEqual(code, 0)
        sortie = repo / ".claude" / "tableau-de-bord"
        interne = (sortie / "interne.html").read_text(encoding="utf-8")
        client = (sortie / "client.html").read_text(encoding="utf-8")
        self.assertNotIn("PR non lues", interne)  # sans remote, gh n'est pas appelé
        self.assertIn("<title>Tableau de bord · neuf</title>", interne)
        self.assertIn("<title>neuf · avancement</title>", client)
        self.assertEqual(donnees(interne)["en_bref"]["branche"], "master")
        self.assertEqual(donnees(client)["projet"], "neuf")
        self.assertTrue((sortie / ".genere-interne").exists())
        self.assertTrue((sortie / ".genere-client").exists())
        self.assertNotIn("__DONNEES__", interne + client)

    def avertissements(self, fichiers):
        repo = repo_demo(Path(self.tmp.name) / "p", [("init", {"a.txt": "a", **fichiers})])
        generer.generer(repo, executer=gh_absent, maintenant="2026-10-09 10:00")
        html = (repo / ".claude" / "tableau-de-bord" / "interne.html").read_text(encoding="utf-8")
        return donnees(html)

    def test_aucune_source_de_specs_pas_d_avertissement(self):
        # Un projet sans specs l'est par choix (2026-10-12) : rien à signaler.
        d = self.avertissements({})
        self.assertFalse([a for a in d["reperes"]["avertissements"] if a.startswith("Specs absentes")])

    def test_openspec_seul_pas_d_avertissement_et_une_entree(self):
        d = self.avertissements({"openspec/changes/c/proposal.md": "# Mon change\n",
                                 "openspec/changes/c/tasks.md": "- [x] a\n- [ ] b\n"})
        self.assertFalse([a for a in d["reperes"]["avertissements"] if a.startswith("Specs absentes")])
        self.assertEqual([(s["titre"], s["faites"], s["nb"], s["etat"]) for s in d["specs"]],
                         [("Mon change", 1, 2, "en cours")])
        self.assertEqual(len(d["en_cours"]["taches"]), 1)

    def test_sans_vue_client_seule_la_vue_interne(self):
        repo = repo_demo(Path(self.tmp.name) / "r", [("init", {"a.txt": "a"})])
        sortie = repo / ".claude" / "tableau-de-bord"
        sortie.mkdir(parents=True)
        for vieux in ("client.html", ".genere-client", ".bloque-client", ".signale-bloque-client"):
            (sortie / vieux).write_text("vieux\n", encoding="utf-8")
        (repo / ".claude" / "tableau-de-bord.yaml").write_text(
            "vue_client: false\ninterdits: [init]\n", encoding="utf-8")
        self.assertEqual(generer.generer(repo, executer=gh_absent, maintenant="2026-10-09 10:00"), 0)
        self.assertTrue((sortie / "interne.html").exists())
        self.assertTrue((sortie / ".genere-interne").exists())
        for vieux in ("client.html", ".genere-client", ".bloque-client", ".signale-bloque-client"):
            self.assertFalse((sortie / vieux).exists(), vieux)
        self.assertFalse((sortie / "erreurs.log").exists())

    def test_avertit_quand_artifacts_client_sans_vue_client(self):
        texte = ("Vue client désactivée : le yaml a artifacts.client sans vue_client. "
                 "Ajouter vue_client: true pour la garder.")
        cas = {f"artifacts:\n  client: {ARTIFACT}CCC\n": True,
               f"vue_client: true\nartifacts:\n  client: {ARTIFACT}CCC\n": False,
               f"vue_client: false\nartifacts:\n  client: {ARTIFACT}CCC\n": False,
               f"artifacts:\n  interne: {ARTIFACT}III\n": False}
        for i, (contenu, avertit) in enumerate(cas.items()):
            with self.subTest(yaml=contenu):
                repo = repo_demo(Path(self.tmp.name) / f"r{i}", [("init", {"a.txt": "a", ".claude/tableau-de-bord.yaml": contenu})])
                generer.generer(repo, executer=gh_absent, maintenant="2026-10-09 10:00")
                sortie = repo / ".claude" / "tableau-de-bord"
                interne = donnees((sortie / "interne.html").read_text(encoding="utf-8"))
                self.assertEqual(texte in interne["reperes"]["avertissements"], avertit)
                marqueur = sortie / ".avertit-client"
                self.assertEqual(marqueur.exists(), avertit)
                if avertit:
                    self.assertEqual(marqueur.read_text(encoding="utf-8"), texte + "\n")

    def test_marqueur_avertit_client_efface_une_fois_corrige(self):
        repo = repo_demo(Path(self.tmp.name) / "r", [("init", {"a.txt": "a", ".claude/tableau-de-bord.yaml":
                         f"artifacts:\n  client: {ARTIFACT}CCC\n"})])
        generer.generer(repo, executer=gh_absent, maintenant="2026-10-09 10:00")
        marqueur = repo / ".claude" / "tableau-de-bord" / ".avertit-client"
        self.assertTrue(marqueur.exists())
        (repo / ".claude" / "tableau-de-bord.yaml").write_text(
            f"vue_client: false\nartifacts:\n  client: {ARTIFACT}CCC\n", encoding="utf-8")
        generer.generer(repo, executer=gh_absent, maintenant="2026-10-09 10:00")
        self.assertFalse(marqueur.exists())

    def test_generer_sans_vue_client_par_defaut(self):
        repo = repo_demo(Path(self.tmp.name) / "r", [("init", {"a.txt": "a"})])
        (repo / ".claude").mkdir(exist_ok=True)
        (repo / ".claude" / "tableau-de-bord.yaml").write_text("nom: demo\n", encoding="utf-8")
        self.assertEqual(generer.generer(repo, executer=gh_absent, maintenant="2026-10-09 10:00"), 0)
        sortie = repo / ".claude" / "tableau-de-bord"
        self.assertTrue((sortie / "interne.html").exists())
        self.assertFalse((sortie / "client.html").exists())

    def test_sans_vue_client_a_publier_client_sort_en_1(self):
        repo = repo_demo(Path(self.tmp.name) / "r", [("init", {"a.txt": "a"})])
        sortie = repo / ".claude" / "tableau-de-bord"
        sortie.mkdir(parents=True)
        (sortie / ".genere-client").write_text("abc\n", encoding="utf-8")
        (repo / ".claude" / "tableau-de-bord.yaml").write_text("vue_client: false\n", encoding="utf-8")
        res = subprocess.run(["bash", str(A_PUBLIER), "client"], cwd=repo, capture_output=True, text=True)
        self.assertEqual(res.returncode, 1)
        (repo / ".claude" / "tableau-de-bord.yaml").write_text("vue_client: true\n", encoding="utf-8")
        # Une empreinte seule, sans page contrôlée derrière, ne suffit pas.
        res = subprocess.run(["bash", str(A_PUBLIER), "client"], cwd=repo, capture_output=True, text=True)
        self.assertEqual(res.returncode, 1)
        generer.generer(repo, executer=gh_absent, maintenant="2026-10-09 10:00")
        res = subprocess.run(["bash", str(A_PUBLIER), "client"], cwd=repo, capture_output=True, text=True)
        self.assertEqual(res.returncode, 0)

    def test_json_echappe_la_fermeture_de_script(self):
        repo = repo_demo(Path(self.tmp.name) / "r", [("Ajout <!--<script></script><b>x</b>", {"a.txt": "a"})])
        generer.generer(repo, executer=gh_absent, maintenant="2026-10-09 10:00")
        interne = (repo / ".claude/tableau-de-bord/interne.html").read_text(encoding="utf-8")
        bloc = re.search(r'<script id="donnees" type="application/json">(.*?)</script>', interne, re.S).group(1)
        self.assertNotIn("<", bloc)
        self.assertEqual(json.loads(bloc)["fil"][0]["titre"], "Ajout <!--<script></script><b>x</b>")

    def test_tdb_sortie_change_le_dossier(self):
        repo = repo_demo(Path(self.tmp.name) / "r", [("init", {"a.txt": "a"})])
        ailleurs = Path(self.tmp.name) / "sortie"
        with mock.patch.dict(os.environ, {"TDB_SORTIE": str(ailleurs)}):
            generer.generer(repo, executer=gh_absent, maintenant="2026-10-09 10:00")
        self.assertTrue((ailleurs / "interne.html").exists())
        self.assertFalse((repo / ".claude").exists())

    def test_empreinte_ignore_la_date(self):
        repo = repo_demo(Path(self.tmp.name) / "r", [("init", {"a.txt": "a"})])
        sortie = repo / ".claude" / "tableau-de-bord"
        generer.generer(repo, executer=gh_absent, maintenant="2026-10-09 10:00")
        avant = (sortie / "interne.html").read_text(encoding="utf-8")
        generer.generer(repo, executer=gh_absent, maintenant="2026-10-10 18:45")
        apres = (sortie / "interne.html").read_text(encoding="utf-8")
        self.assertNotEqual(avant, apres)
        self.assertEqual(empreinte(avant), empreinte(apres))
        self.assertNotEqual(empreinte(avant), empreinte(avant.replace("init", "autre")))

    def test_a_publier_puis_marquer(self):
        repo = repo_demo(Path(self.tmp.name) / "r", [("init", {"a.txt": "a", ".claude/tableau-de-bord.yaml": "vue_client: true\n"})])
        sortie = repo / ".claude" / "tableau-de-bord"
        generer.generer(repo, executer=gh_absent, maintenant="2026-10-09 10:00")
        self.assertTrue(a_publier(sortie, "interne"))
        marquer(sortie, "interne")
        self.assertFalse(a_publier(sortie, "interne"))
        self.assertTrue(a_publier(sortie, "client"))
        generer.generer(repo, executer=gh_absent, maintenant="2026-10-11 09:00")
        self.assertFalse(a_publier(sortie, "interne"))

    def test_a_publier_sh(self):
        repo = repo_demo(Path(self.tmp.name) / "r", [("init", {"a.txt": "a", ".claude/tableau-de-bord.yaml": "vue_client: true\n"})])
        generer.generer(repo, executer=gh_absent, maintenant="2026-10-09 10:00")

        def lancer(*args):
            return subprocess.run(["bash", str(A_PUBLIER), *args], cwd=repo,
                                  capture_output=True, text=True).returncode

        self.assertEqual(lancer("interne"), 0)
        self.assertEqual(lancer("--marquer", "interne"), 0)
        self.assertEqual(lancer("interne"), 1)
        self.assertEqual(lancer("client"), 0)
        self.assertEqual(lancer("autre"), 2)

    def test_fuite_bloque_le_client_pas_l_interne(self):
        repo = repo_demo(Path(self.tmp.name) / "r", [
            ("init", {".claude/tableau-de-bord.yaml": "vue_client: true\ndomaines_publics: [Documentation]\n"}),
            (f"Doc : voir {DOSSIER_MAC}x/notes", {"docs/notes.md": "notes"}),
        ])
        erreur = io.StringIO()
        with redirect_stderr(erreur):
            code = generer.generer(repo, executer=gh_absent, maintenant="2026-10-09 10:00")
        self.assertEqual(code, 0)
        self.assertEqual(erreur.getvalue(), "")  # hors terminal, le log suffit
        sortie = repo / ".claude" / "tableau-de-bord"
        self.assertEqual((sortie / ".bloque-client").read_text(encoding="utf-8"), f"chemin local : {DOSSIER_MAC}\n")
        self.assertIn(f"{DOSSIER_MAC}x/notes", (sortie / "interne.html").read_text(encoding="utf-8"))
        self.assertFalse((sortie / "client.html").exists())
        self.assertFalse((sortie / ".genere-client").exists())
        log = (sortie / "erreurs.log").read_text(encoding="utf-8")
        self.assertIn("2026-10-09 10:00 vue client bloquée : chemin local", log)

    def test_fuite_retire_l_ancien_client(self):
        # Revue de sécurité du 2026-10-10 : l'ancienne page, contrôlée avec l'ancienne config,
        # contient le mot devenu interdit. Gardée avec son .genere-client, la fin de tour
        # demandait de la publier.
        repo = repo_demo(Path(self.tmp.name) / "r", [
            ("init", {".claude/tableau-de-bord.yaml": "vue_client: true\ndomaines_publics: [Documentation]\n"}),
            ("Doc propre", {"docs/notes.md": "notes"}),
        ])
        sortie = repo / ".claude" / "tableau-de-bord"
        generer.generer(repo, executer=gh_absent, maintenant="2026-10-09 10:00")
        self.assertTrue((sortie / "client.html").exists())
        (repo / ".claude/tableau-de-bord.yaml").write_text(
            "vue_client: true\ndomaines_publics: [Documentation]\ninterdits: [propre]\n", encoding="utf-8")
        with redirect_stderr(io.StringIO()):
            generer.generer(repo, executer=gh_absent, maintenant="2026-10-09 11:00")
        self.assertFalse((sortie / "client.html").exists())
        self.assertFalse((sortie / ".genere-client").exists())
        res = subprocess.run(["bash", str(A_PUBLIER), "client"], cwd=repo, capture_output=True, text=True)
        self.assertEqual(res.returncode, 1)
        self.assertIn("mot interdit : propre", (sortie / "erreurs.log").read_text(encoding="utf-8"))
        self.assertTrue((sortie / ".bloque-client").exists())
        # Le motif retiré, la vue client est réécrite et le marqueur disparaît.
        (repo / ".claude/tableau-de-bord.yaml").write_text(
            "vue_client: true\ndomaines_publics: [Documentation]\n", encoding="utf-8")
        generer.generer(repo, executer=gh_absent, maintenant="2026-10-09 12:00")
        self.assertFalse((sortie / ".bloque-client").exists())

    def test_interdit_present_seulement_dans_le_gabarit_ne_bloque_pas(self):
        repo = repo_demo(Path(self.tmp.name) / "r", [
            ("init", {".claude/tableau-de-bord.yaml": "vue_client: true\ndomaines_publics: [Code]\n"
                      "interdits: [infra, projet, data, button]\n"}),
            ("Ajout du parseur", {"src/a.py": "1"}),
        ])
        with redirect_stderr(io.StringIO()) as erreur:
            generer.generer(repo, executer=gh_absent, maintenant="2026-10-09 10:00")
        sortie = repo / ".claude" / "tableau-de-bord"
        self.assertTrue((sortie / "client.html").exists(), erreur.getvalue())
        self.assertFalse((sortie / "erreurs.log").exists())

    def test_gabarits_complets_et_autonomes(self):
        repo = repo_demo(Path(self.tmp.name) / "r", [("init", {"a.txt": "a", ".claude/tableau-de-bord.yaml": "vue_client: true\n"})])
        generer.generer(repo, executer=gh_absent, maintenant="2026-10-09 10:00")
        commun_css = (generer.MODELES / "commun.css").read_text(encoding="utf-8").strip()
        commun_js = (generer.MODELES / "commun.js").read_text(encoding="utf-8").strip()
        for vue in ("interne", "client"):
            page = (repo / f".claude/tableau-de-bord/{vue}.html").read_text(encoding="utf-8")
            self.assertNotRegex(page, r"__[A-Z_]+__")
            self.assertIn(commun_css, page)
            self.assertIn(commun_js, page)
            self.assertNotRegex(page, r'<link[^>]+href=')
            scripts = re.findall(r'<script[^>]+src=[^>]*>', page)
            if vue == "client":
                self.assertEqual(scripts, [])
                self.assertNotIn("md-corps", page)  # ni le CSS ni le JS du rendu markdown
            else:
                self.assertIn((generer.MODELES / "markdown.js").read_text(encoding="utf-8").strip(), page)
                self.assertIn((generer.MODELES / "markdown.css").read_text(encoding="utf-8").strip(), page)
                # Seuls marked et DOMPurify, de cdnjs, en version figée et avec empreinte SRI.
                self.assertEqual(len(scripts), 2)
                for s in scripts:
                    self.assertRegex(s, r'src="https://cdnjs\.cloudflare\.com/ajax/libs/'
                                        r'(marked/\d+\.\d+\.\d+/lib/marked\.umd\.min\.js|'
                                        r'dompurify/\d+\.\d+\.\d+/purify\.min\.js)"')
                    self.assertRegex(s, r'integrity="sha512-[A-Za-z0-9+/]{86}=="')
                    self.assertIn('crossorigin="anonymous"', s)
                    self.assertIn('referrerpolicy="no-referrer"', s)

    def _repo_openspec(self, nom: str, yaml: str) -> Path:
        repo = repo_demo(Path(self.tmp.name) / nom, [
            ("init", {".claude/tableau-de-bord.yaml": "vue_client: true\n" + yaml}),
            ("Change", {"openspec/changes/c/proposal.md": "# Change Visible\n\nJetonProposal\n",
                        "openspec/changes/c/.openspec.yaml": "created: 2026-10-08\n",
                        "openspec/changes/c/design.md": "# D\n\nJetonDesign </script><b>x</b>\n",
                        "openspec/changes/c/specs/cap/spec.md": "# Cap\n\nJetonCapacite\n",
                        "openspec/changes/c/tasks.md": "## 1. G\n\n- [ ] JetonTache\n",
                        "openspec/specs/cap/spec.md": "# Cap\n\nJetonSpecCourante\n"}),
        ])
        generer.generer(repo, executer=gh_absent, maintenant="2026-10-10 10:00")
        return repo / ".claude" / "tableau-de-bord"

    def test_markdown_openspec_dans_l_interne(self):
        sortie = self._repo_openspec("i", "nom: X\n")
        interne = (sortie / "interne.html").read_text(encoding="utf-8")
        d = donnees(interne)
        self.assertEqual([f["chemin"] for f in d["markdown"]], [
            "openspec/changes/c/proposal.md", "openspec/changes/c/design.md",
            "openspec/changes/c/specs/cap/spec.md", "openspec/changes/c/tasks.md",
            "openspec/specs/cap/spec.md"])
        self.assertIn("JetonDesign </script>", d["markdown"][1]["texte"])
        self.assertNotIn("</script><b>", interne)  # le JSON injecté échappe chaque `<`
        self.assertEqual(d["specs"][0]["date"], "2026-10-08")
        self.assertEqual(d["specs"][0]["design"], "openspec/changes/c/design.md")

    def test_markdown_openspec_jamais_dans_le_client(self):
        tous = ("domaines_publics: [Spécifications, Code, Documentation, Tests, Infra, Livraison, "
                "Organisation]\n")
        for i, yaml in enumerate(("nom: X\n", tous)):
            with self.subTest(yaml=yaml):
                sortie = self._repo_openspec(f"c{i}", yaml)
                client = (sortie / "client.html").read_text(encoding="utf-8")  # contrôle passé
                self.assertFalse((sortie / ".bloque-client").exists())
                for jeton in ("JetonProposal", "JetonDesign", "JetonCapacite", "JetonTache",
                              "JetonSpecCourante", "proposal.md", "cdnjs", "md-corps", "2026-10-08"):
                    self.assertNotIn(jeton, client)
                self.assertNotIn("markdown", donnees(client))
        self.assertIn("Change Visible", client)  # Spécifications public : seul le titre passe

    def _client_avec_specs(self, yaml: str) -> dict:
        repo = repo_demo(Path(self.tmp.name) / "r", [
            ("init", {".claude/tableau-de-bord.yaml": "vue_client: true\n" + yaml}),
            ("Specs", {
                "docs/superpowers/specs/2026-10-01-secrete-design.md": "# Spec Secretissime\n",
                "openspec/changes/c/proposal.md": "# Change Confidentiel\n",
                "openspec/changes/c/tasks.md": "- [x] a\n- [ ] b\n",
                "openspec/changes/archive/2026-09-01-vieux/proposal.md": "# Archive Discrete\n",
                "openspec/changes/archive/2026-09-01-vieux/tasks.md": "- [x] a\n"}),
        ])
        generer.generer(repo, executer=gh_absent, maintenant="2026-10-10 10:00")
        client = (repo / ".claude" / "tableau-de-bord" / "client.html").read_text(encoding="utf-8")
        if "Spécifications" not in yaml:
            for mot in ("Secretissime", "Confidentiel", "Discrete"):
                self.assertNotIn(mot, client)
        return donnees(client)

    def test_client_sans_specifications_public_aucune_spec(self):
        d = self._client_avec_specs("domaines_publics: [Code]\n")
        self.assertEqual(d["specs"], [])
        self.assertEqual(d["prochaines"], [])

    def test_client_sans_domaines_publics_aucune_spec(self):
        d = self._client_avec_specs("nom: X\n")
        self.assertEqual((d["specs"], d["prochaines"]), ([], []))

    def test_client_avec_specifications_public_a_les_specs(self):
        d = self._client_avec_specs("domaines_publics: [Spécifications]\n")
        titres = {s["titre"] for s in d["specs"]}
        self.assertTrue({"Spec Secretissime", "Change Confidentiel"} <= titres)
        self.assertNotIn("Archive Discrete", titres)  # spec archivée : ni livrée ni à venir côté client
        self.assertTrue(d["prochaines"])
        self.assertEqual(set(d["specs"][0]), {"titre", "etat", "faites", "nb"})

    def test_interne_garde_les_specs_sans_specifications_public(self):
        repo = repo_demo(Path(self.tmp.name) / "r", [
            ("init", {".claude/tableau-de-bord.yaml": "vue_client: true\ndomaines_publics: [Code]\n"}),
            ("Spec", {"docs/superpowers/specs/2026-10-01-a-design.md": "# Spec Interne\n"}),
        ])
        generer.generer(repo, executer=gh_absent, maintenant="2026-10-10 10:00")
        interne = (repo / ".claude" / "tableau-de-bord" / "interne.html").read_text(encoding="utf-8")
        self.assertEqual([s["titre"] for s in donnees(interne)["specs"]], ["Spec Interne"])

    def test_fuite_controlee_meme_avec_specifications_public(self):
        repo = repo_demo(Path(self.tmp.name) / "r", [
            ("init", {".claude/tableau-de-bord.yaml":
                      "vue_client: true\ndomaines_publics: [Spécifications]\ninterdits: [Confidentiel]\n"}),
            ("Spec", {"docs/superpowers/specs/2026-10-01-a-design.md": "# Spec Confidentiel\n"}),
        ])
        generer.generer(repo, executer=gh_absent, maintenant="2026-10-10 10:00")
        self.assertFalse((repo / ".claude" / "tableau-de-bord" / "client.html").exists())

    def test_client_ne_revele_pas_les_domaines_prives(self):
        repo = repo_demo(Path(self.tmp.name) / "r", [
            ("init", {".claude/tableau-de-bord.yaml": (
                "vue_client: true\ndomaines: [Public, Secretissime]\n"
                "regles:\n  - {motif: 'pub/**', domaine: Public}\n"
                "  - {motif: 'sec/**', domaine: Secretissime}\n"
                "domaines_publics: [Public]\n")}),
            ("Chose publique", {"pub/a.txt": "1"}),
            ("Chose secrète", {"sec/a.txt": "1"}),
        ])
        generer.generer(repo, executer=gh_absent, maintenant="2026-10-09 10:00")
        sortie = repo / ".claude" / "tableau-de-bord"
        client = (sortie / "client.html").read_text(encoding="utf-8")
        interne = (sortie / "interne.html").read_text(encoding="utf-8")
        self.assertNotIn("Secretissime", client)
        self.assertEqual(set(donnees(client)["couleurs"]), {"Public"})
        self.assertIn("Secretissime", donnees(interne)["couleurs"])
        self.assertEqual(donnees(client)["couleurs"]["Public"], donnees(interne)["couleurs"]["Public"])

    def test_url_du_repo_sans_identifiants_ni_port(self):
        cas = {
            "https://user:ghp_secret@github.com/o/r.git": "https://github.com/o/r",
            "https://ghp_secret@github.com:443/o/r/": "https://github.com/o/r",
            "ssh://git@github.com:22/o/r.git": "https://github.com/o/r",
            "git@github.com:o/r.git": "https://github.com/o/r",
            "github.com:o/r.git": "https://github.com/o/r",
            "https://github.com/o/r": "https://github.com/o/r",
        }
        for brut, attendu in cas.items():
            with self.subTest(brut=brut):
                repo = repo_demo(Path(self.tmp.name) / str(abs(hash(brut))), [("init", {"a.txt": "a"})])
                subprocess.run(["git", "remote", "add", "origin", brut], cwd=repo, check=True)
                self.assertEqual(generer.url_du_repo(repo), attendu)

    def test_yaml_invalide_sort_en_1_avec_le_champ(self):
        repo = repo_demo(Path(self.tmp.name) / "r", [
            ("init", {".claude/tableau-de-bord.yaml": "vue_client: true\ndomaines_publics: [Nulle part]\n"})])
        res = subprocess.run([sys.executable, str(GENERER_PY), str(repo)], capture_output=True,
                             text=True)
        self.assertEqual(res.returncode, 1, res.stderr)
        self.assertIn("domaines_publics", res.stderr)


    def test_prs_de_gh_dans_les_vues(self):
        spec = "docs/superpowers/specs/2026-10-01-truc-design.md"
        repo = repo_demo(Path(self.tmp.name) / "r", [
            ("Spec", {spec: "# Truc\n",
                      "docs/superpowers/plans/2026-10-02-truc.md": "# Plan\n\n- [ ] a\n"}),
        ])
        prs = [
            {"number": 5, "title": "Travail en cours", "body": "", "state": "OPEN", "mergedAt": None,
             "createdAt": "2026-10-05T09:00:00Z", "url": "https://github.com/o/r/pull/5",
             "headRefName": "feat/a",
             "statusCheckRollup": [{"status": "COMPLETED", "conclusion": "FAILURE"}]},
            {"number": 4, "title": "Livraison du truc", "body": f"Livre {spec}", "state": "MERGED",
             "mergedAt": "2026-10-04T10:00:00Z", "createdAt": "2026-10-03T08:00:00Z",
             "url": "https://github.com/o/r/pull/4", "headRefName": "feat/truc",
             "statusCheckRollup": []},
        ]
        subprocess.run(["git", "remote", "add", "origin", "https://github.com/o/r.git"], cwd=repo, check=True)
        generer.generer(repo, executer=faux_gh(prs), maintenant="2026-10-09 10:00")
        interne = donnees((repo / ".claude/tableau-de-bord/interne.html").read_text(encoding="utf-8"))
        self.assertEqual(interne["en_bref"]["prs_ouvertes"], 1)
        self.assertEqual([(p["numero"], p["ci"]) for p in interne["en_cours"]["prs"]], [(5, "échec")])
        self.assertEqual([(s["etat"], s["pr"]) for s in interne["specs"]], [("livrée", 4)])
        self.assertEqual(interne["en_bref"]["livrees"], 1)

    def test_points_ouverts_du_journal(self):
        repo = repo_demo(Path(self.tmp.name) / "r", [
            ("init", {".claude/tableau-de-bord.yaml": "vue_client: true\ndomaines_publics: [Code]\n",
                      ".claude/tableau-de-bord/journal.json": json.dumps([
                          {"date": "2026-01-01", "domaine": "points-ouverts", "titre": "Choisir l'hébergeur",
                           "public": True}])}),
        ])
        generer.generer(repo, executer=gh_absent, maintenant="2026-10-09 10:00")
        sortie = repo / ".claude" / "tableau-de-bord"
        interne = donnees((sortie / "interne.html").read_text(encoding="utf-8"))
        client = donnees((sortie / "client.html").read_text(encoding="utf-8"))
        self.assertIn("Choisir l'hébergeur", [p["texte"] for p in interne["points_ouverts"]])
        self.assertNotIn("points-ouverts", [a["domaine"] for a in interne["fil"]])
        self.assertNotIn("Choisir", json.dumps(client, ensure_ascii=False))

    def test_echec_de_generation_marque_puis_efface(self):
        repo = repo_demo(Path(self.tmp.name) / "r", [
            ("init", {".claude/tableau-de-bord.yaml": "vue_client: true\ndomaines_publics: [Nulle part]\n"})])
        sortie = repo / ".claude" / "tableau-de-bord"
        with redirect_stderr(io.StringIO()):
            self.assertEqual(generer.generer(repo, executer=gh_absent, maintenant="2026-10-09 10:00"), 1)
        self.assertIn("domaines_publics", (sortie / ".echec-generation").read_text(encoding="utf-8"))
        (repo / ".claude/tableau-de-bord.yaml").write_text("vue_client: true\nnom: r\n", encoding="utf-8")
        self.assertEqual(generer.generer(repo, executer=gh_absent, maintenant="2026-10-09 10:00"), 0)
        self.assertFalse((sortie / ".echec-generation").exists())

    def client_genere(self):
        repo = repo_demo(Path(self.tmp.name) / "r", [("init", {"a.txt": "a", ".claude/tableau-de-bord.yaml": "vue_client: true\n"})])
        generer.generer(repo, executer=gh_absent, maintenant="2026-10-09 10:00")
        return repo, repo / ".claude" / "tableau-de-bord"

    def lancer(self, repo, *args):
        return subprocess.run(["bash", str(A_PUBLIER), *args], cwd=repo,
                              capture_output=True, text=True).returncode

    def test_client_bloque_ni_a_publier_ni_marquable(self):
        repo, sortie = self.client_genere()
        (sortie / ".bloque-client").write_text("mot interdit : acme\n", encoding="utf-8")
        self.assertEqual(self.lancer(repo, "client"), 1)
        self.assertEqual(self.lancer(repo, "--marquer", "client"), 1)
        self.assertFalse((sortie / ".publie-client").exists())

    def test_client_apres_echec_de_generation_pas_a_publier(self):
        repo, sortie = self.client_genere()
        (sortie / ".echec-generation").write_text("yaml : illisible\n", encoding="utf-8")
        self.assertEqual(self.lancer(repo, "client"), 1)
        self.assertEqual(self.lancer(repo, "--marquer", "client"), 1)
        # L'interne reste publiable : elle n'est jamais partagée.
        self.assertEqual(self.lancer(repo, "interne"), 0)

    def test_client_modifie_apres_controle_pas_a_publier(self):
        repo, sortie = self.client_genere()
        page = sortie / "client.html"
        page.write_text(page.read_text(encoding="utf-8").replace("</body>", f"{DOSSIER_MAC}x</body>"),
                        encoding="utf-8")
        self.assertEqual(self.lancer(repo, "client"), 1)
        page.unlink()
        self.assertEqual(self.lancer(repo, "client"), 1)

    def test_client_yaml_invalide_pas_a_publier(self):
        repo, sortie = self.client_genere()
        (repo / ".claude" / "tableau-de-bord.yaml").write_text("vue_client: 'non'\n", encoding="utf-8")
        self.assertEqual(self.lancer(repo, "client"), 1)
        self.assertEqual(self.lancer(repo, "--marquer", "client"), 1)
        self.assertFalse((sortie / ".publie-client").exists())

    def test_exception_dans_le_controle_retire_le_client(self):
        repo, sortie = self.client_genere()
        self.assertTrue((sortie / "client.html").exists())
        with mock.patch("generer.controler_vue", side_effect=RuntimeError("contrôle cassé")), \
                self.assertRaises(RuntimeError):
            generer.generer(repo, executer=gh_absent, maintenant="2026-10-09 11:00")
        self.assertFalse((sortie / "client.html").exists())
        self.assertFalse((sortie / ".genere-client").exists())

    def node(self, script: str) -> str:
        import shutil
        if not shutil.which("node"):
            self.skipTest("node absent")
        js = (SCRIPTS.parent / "modeles" / "commun.js").read_text(encoding="utf-8")
        res = subprocess.run(["node", "-e", "const D = {};\n" + js + "\n" + script],
                             capture_output=True, text=True)
        self.assertEqual(res.returncode, 0, res.stderr)
        return res.stdout

    def test_dates_echappees_dans_les_gabarits(self):
        self.assertNotIn("<", self.node("process.stdout.write(dfr('<i>-<b>-<u>x'));"))

    def test_liens_non_http_neutralises_dans_les_gabarits(self):
        sortie = self.node("process.stdout.write(JSON.stringify([urlSure('javascript:alert(1)'), "
                           "urlSure(' JavaScript:x'), urlSure('https://a.b/c'), urlSure(null)]));")
        self.assertEqual(json.loads(sortie), [None, None, "https://a.b/c", None])

    def test_gabarits_passent_les_liens_par_url_sure(self):
        client = (SCRIPTS.parent / "modeles" / "client.html").read_text(encoding="utf-8")
        interne = (SCRIPTS.parent / "modeles" / "interne.html").read_text(encoding="utf-8")
        self.assertNotIn('href="${esc(d.url)}"', client)
        self.assertIn("urlSure(", client)
        self.assertIn("urlSure(", interne)
        self.assertNotIn('href="${esc(a.lien)}"', interne)

    def test_exception_marque_l_echec(self):
        repo = repo_demo(Path(self.tmp.name) / "r", [("init", {"a.txt": "a"})])
        with mock.patch("generer.lire_commits", side_effect=RuntimeError("git cassé")), \
                self.assertRaises(RuntimeError):
            generer.generer(repo, executer=gh_absent, maintenant="2026-10-09 10:00")
        marqueur = repo / ".claude/tableau-de-bord/.echec-generation"
        self.assertIn("git cassé", marqueur.read_text(encoding="utf-8"))

    def test_verifier_config_valide(self):
        repo = repo_demo(Path(self.tmp.name) / "valide", [("init", {"a.txt": "a"})])
        res = subprocess.run([sys.executable, str(GENERER_PY), "--verifier-config", str(repo)],
                             capture_output=True, text=True)
        self.assertEqual(res.returncode, 0)
        self.assertEqual(res.stdout.strip(), "Configuration valide")
        self.assertEqual(res.stderr, "")
        self.assertFalse((repo / ".claude" / "tableau-de-bord").exists())
        self.assertFalse((repo / ".echec-generation").exists())

    def test_verifier_config_invalide(self):
        repo = repo_demo(Path(self.tmp.name) / "invalide", [
            ("init", {".claude/tableau-de-bord.yaml": (
                "nom: test\nlive:\n  titre: Test\n  sources:\n"
                "    - id: s\n      titre: S\n      connecteur: C\n      outil: delete_x\n"
                "  indicateurs:\n    - titre: T\n      source: s\n      format: nombre\n")})])
        res = subprocess.run([sys.executable, str(GENERER_PY), "--verifier-config", str(repo)],
                             capture_output=True, text=True)
        self.assertEqual(res.returncode, 1)
        self.assertIn("Configuration invalide", res.stderr)
        self.assertIn("champ « live »", res.stderr)
        self.assertFalse((repo / ".claude" / "tableau-de-bord").exists())
        self.assertFalse((repo / ".echec-generation").exists())


if __name__ == "__main__":
    unittest.main()
