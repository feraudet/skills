"""Vue interne réduite au nécessaire : sections vides masquées, `sections` et `fil_domaines` du yaml,
pas de captures Playwright ni d'avertissements sur une source absente.

Principe : n'afficher que le nécessaire.
Le script de la page tourne sous node avec un faux `document` : on lit le HTML posé dans #app.
"""
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tests.aide import repo_demo
import generer
from tdb.config import ErreurConfig, charger_config
from tdb.documents import lire_documents

SANS_ENV = {"TDB_CONFIG": "", "TDB_SORTIE": ""}

# Faux DOM : tout ce que la page ne lit pas répond « rien » ; #app garde son innerHTML.
FAUX_DOM = r"""
const vide = () => null;
const app = { innerHTML: '' };
const donnees = { textContent: require('fs').readFileSync(0, 'utf8') };
global.window = { addEventListener: vide };
global.document = {
  readyState: 'complete',
  getElementById: id => id === 'donnees' ? donnees : id === 'app' ? app : null,
  querySelector: vide, querySelectorAll: () => [], addEventListener: vide,
  documentElement: { style: { setProperty: vide } },
};
"""


def gh_absent(*args, **kwargs):
    raise FileNotFoundError("gh")


def donnees(html: str) -> dict:
    return json.loads(re.search(r'<script id="donnees" type="application/json">(.*?)</script>', html, re.S).group(1))


def rendu(html: str) -> str:
    """HTML que le script de la page pose dans #app."""
    if not shutil.which("node"):
        raise unittest.SkipTest("node absent")
    script = re.findall(r"<script>(.*?)</script>", html, re.S)[-1]
    res = subprocess.run(["node", "-e", FAUX_DOM + script + "\nprocess.stdout.write(app.innerHTML);"],
                         input=json.dumps(donnees(html)), capture_output=True, text=True)
    if res.returncode:
        raise AssertionError(res.stderr)
    return res.stdout


def sections(page: str) -> list[str]:
    return re.findall(r'<section class="card" id="([a-z]+)"', page)


def sommaire(page: str) -> list[str]:
    nav = re.search(r'<nav class="toc".*?</nav>', page, re.S).group(0)
    return re.findall(r'href="#([a-z]+)"', nav)


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        patch = mock.patch.dict(os.environ, SANS_ENV)
        patch.start()
        self.addCleanup(patch.stop)

    def generer(self, fichiers: dict, journal: list | None = None, remote: str | None = None,
                executer=gh_absent) -> str:
        if journal is not None:
            fichiers = {**fichiers, ".claude/tableau-de-bord/journal.json": json.dumps(journal)}
        repo = repo_demo(Path(self.tmp.name) / "p", [("init", {"a.txt": "a", **fichiers})])
        if remote:
            subprocess.run(["git", "remote", "add", "origin", remote], cwd=repo, check=True)
        self.assertEqual(generer.generer(repo, executer=executer, maintenant="2026-10-12 10:00"), 0)
        return (repo / ".claude" / "tableau-de-bord" / "interne.html").read_text(encoding="utf-8")


class TestSectionsVides(Base):
    def test_section_vide_absente_de_la_page_et_du_sommaire(self):
        page = rendu(self.generer({}))
        for absente in ("specs", "documents", "cours", "points"):
            self.assertNotIn(absente, sections(page))
            self.assertNotIn(absente, sommaire(page))
        self.assertIn("fait", sections(page))  # le commit « init »
        self.assertEqual(sections(page), sommaire(page))

    def test_numeros_suivent_les_sections_affichees(self):
        page = rendu(self.generer({}))
        self.assertEqual(re.findall(r'<span class="num">(\d+)</span>', page),
                         [f"{i:02d}" for i in range(1, len(sections(page)) + 1)])

    def test_section_remplie_reste(self):
        page = rendu(self.generer({}, journal=[{"date": "2026-10-12", "domaine": "points-ouverts",
                                                "titre": "Attendre Frédéric"}]))
        self.assertIn("points", sections(page))
        self.assertIn("Attendre Frédéric", page)


class TestSectionsChoisies(Base):
    YAML = ("domaines: [Support, Code]\nsections: [fait, points]\nfil_domaines: [Support]\n")
    JOURNAL = [{"date": "2026-10-12", "domaine": "Support", "titre": "TICKET-4204 commenté"},
               {"date": "2026-10-12", "domaine": "points-ouverts", "titre": "Correctif à faire"}]

    def test_seules_les_sections_choisies(self):
        page = rendu(self.generer({".claude/tableau-de-bord.yaml": self.YAML}, journal=self.JOURNAL))
        self.assertEqual(sections(page), ["fait", "points"])
        self.assertEqual(sommaire(page), ["fait", "points"])

    def test_fil_limite_aux_domaines_choisis(self):
        d = donnees(self.generer({".claude/tableau-de-bord.yaml": self.YAML}, journal=self.JOURNAL))
        self.assertEqual([a["titre"] for a in d["fil"]], ["TICKET-4204 commenté"])
        self.assertEqual([p["texte"] for p in d["points_ouverts"]], ["Correctif à faire"])

    def test_sans_les_cles_rien_ne_change(self):
        d = donnees(self.generer({}))
        self.assertNotIn("sections", d)
        self.assertEqual([a["titre"] for a in d["fil"]], ["init"])


class TestConfigSections(unittest.TestCase):
    def charger(self, yaml_texte: str):
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / ".claude").mkdir()
            (Path(t) / ".claude" / "tableau-de-bord.yaml").write_text(yaml_texte, encoding="utf-8")
            with mock.patch.dict(os.environ, SANS_ENV):
                return charger_config(Path(t))

    def test_section_inconnue_refusee(self):
        with self.assertRaises(ErreurConfig) as e:
            self.charger("sections: [fait, menu]\n")
        self.assertEqual(e.exception.champ, "sections")

    def test_sections_liste_non_vide(self):
        for texte in ("sections: []\n", "sections: fait\n"):
            with self.assertRaises(ErreurConfig) as e:
                self.charger(texte)
            self.assertEqual(e.exception.champ, "sections")

    def test_fil_domaine_inconnu_refuse(self):
        with self.assertRaises(ErreurConfig) as e:
            self.charger("domaines: [Code]\nfil_domaines: [Support]\n")
        self.assertEqual(e.exception.champ, "fil_domaines")

    def test_valeurs_gardees(self):
        c = self.charger(TestSectionsChoisies.YAML)
        self.assertEqual((c.sections, c.fil_domaines), (["fait", "points"], ["Support"]))


class TestBruit(Base):
    def test_captures_playwright_pas_des_documents(self):
        with tempfile.TemporaryDirectory() as t:
            repo = repo_demo(Path(t), [("init", {"a.txt": "a"})])
            (repo / ".playwright-mcp").mkdir()
            (repo / ".playwright-mcp" / "ecran.png").write_bytes(b"png")
            self.assertEqual([d.chemin for d in lire_documents(repo, charger_config(repo), [])], [])

    def test_sans_remote_ni_specs_aucun_avertissement(self):
        d = donnees(self.generer({}))
        self.assertEqual(d["reperes"]["avertissements"], [])

    def test_avec_remote_gh_absent_avertit_toujours(self):
        d = donnees(self.generer({}, remote="https://github.com/o/r.git"))
        self.assertTrue([a for a in d["reperes"]["avertissements"] if a.startswith("PR non lues")])


if __name__ == "__main__":
    unittest.main()
