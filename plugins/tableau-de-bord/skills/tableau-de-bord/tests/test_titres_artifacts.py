"""Titres lisibles des Artifacts, trouvés dans le repo sans appel réseau."""
import tempfile
import unittest
from pathlib import Path

from tests.aide import repo_demo, ARTIFACT
from tdb.config import charger_config
from tdb.documents import lire_documents
from tdb.vues import controler_vue, vue_client

URL = f"{ARTIFACT}Kq3VnTr8LmWx2ZpYbHs4Dc"
URL2 = f"{ARTIFACT}Pw7JtNc2RvXm9QeLkFa5Gu"


def titres(repo, config=None):
    config = config or charger_config(repo)
    return {d.url: d.titre for d in lire_documents(repo, config, []) if d.famille == "artifact"}


class TestTitresArtifacts(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def repo(self, fichiers: dict[str, str]):
        return repo_demo(Path(self.tmp.name) / "p", [("init", fichiers)])

    def test_meta_yaml_titre_fr(self):
        repo = self.repo({"src/content/artifacts/x/meta.yaml": (
            f"source: {URL}   # pour mémoire\n"
            "fr:\n  title: \"Un classifieur : comment il décide\"\n"
            "en:\n  title: How a classifier decides\n")})
        self.assertEqual(titres(repo)[URL], "Un classifieur : comment il décide")

    def test_yaml_titre_premier_niveau_puis_nom(self):
        repo = self.repo({"a.yaml": f"lien: {URL}\nname: Nom\ntitre: Titre direct\n",
                          "b.yml": f"x:\n  y: {URL2}\nnom: Mon nom\n"})
        t = titres(repo)
        self.assertEqual(t[URL], "Titre direct")
        self.assertEqual(t[URL2], "Mon nom")

    def test_override_passe_avant_tout(self):
        repo = self.repo({"meta.yaml": f"source: {URL}\ntitle: Titre du yaml\n",
                          ".claude/tableau-de-bord.yaml": f"titres_artifacts:\n  {URL}: Titre choisi\n"})
        self.assertEqual(titres(repo)[URL], "Titre choisi")

    def test_lien_markdown(self):
        repo = self.repo({"README.md": f"Voir [Mon deck]({URL}) et <a href=\"{URL2}\">Ma <b>page</b></a>.\n"})
        t = titres(repo)
        self.assertEqual(t[URL], "Mon deck")
        self.assertEqual(t[URL2], "Ma page")

    def test_lien_dont_le_texte_est_l_url_ne_compte_pas(self):
        repo = self.repo({"README.md": f"[{URL}]({URL}) puis [ici]({URL2}) et [lien]({URL2})\n"})
        t = titres(repo)
        self.assertEqual(t[URL], "Artifact Kq3VnT…")
        self.assertEqual(t[URL2], "Artifact Pw7JtN…")

    def test_frontmatter_title(self):
        repo = self.repo({"blog/post.md": f"---\ntitle: Mon article\nartifact: {URL}\n---\n\nTexte.\n"})
        self.assertEqual(titres(repo)[URL], "Mon article")

    def test_yaml_passe_avant_lien(self):
        repo = self.repo({"meta.yaml": f"source: {URL}\nfr:\n  title: Du yaml\n",
                          "README.md": f"[Du lien]({URL})\n"})
        self.assertEqual(titres(repo)[URL], "Du yaml")

    def test_repli_court(self):
        repo = self.repo({"notes.txt": f"{URL}\n"})
        self.assertEqual(titres(repo)[URL], "Artifact Kq3VnT…")

    def test_titre_trop_long_coupe_et_nettoye(self):
        long = "Mot  " * 60
        repo = self.repo({"meta.yaml": f"source: {URL}\ntitle: \"<i>{long}</i>\"\n"})
        t = titres(repo)[URL]
        self.assertLessEqual(len(t), 120)
        self.assertNotIn("<", t)
        self.assertNotIn("  ", t)
        self.assertTrue(t.startswith("Mot Mot"))

    def test_yaml_malforme_ne_bloque_pas(self):
        repo = self.repo({"casse.yaml": f"source: {URL}\ntitle: [non ferme\n  : :\n",
                          "casse.md": f"---\ntitle: [x\n---\n{URL2}\n"})
        t = titres(repo)
        self.assertEqual(t[URL], "Artifact Kq3VnT…")
        self.assertEqual(t[URL2], "Artifact Pw7JtN…")

    def test_config_du_tableau_de_bord_n_est_pas_une_source(self):
        repo = self.repo({".claude/tableau-de-bord.yaml": "nom: Projet\n",
                          "x.yaml": f"source: {URL}\n",
                          "y.yaml": f"cle: {URL}\nnom: Bon\n"})
        self.assertEqual(titres(repo)[URL], "Bon")

    def test_titre_avec_mot_interdit_bloque_la_vue_client(self):
        repo = self.repo({"meta.yaml": f"source: {URL}\nfr:\n  title: Mission chez Acme\n",
                          ".claude/tableau-de-bord.yaml": (
                              f"vue_client: true\ninterdits: [Acme]\ndocuments_publics:\n  - {URL}\n")})
        config = charger_config(repo)
        docs = lire_documents(repo, config, [])
        vue = vue_client(config, [], [], docs, genere="2026-10-10 10:00")
        self.assertIn("Mission chez Acme", [d["titre"] for d in vue["documents"]])
        self.assertTrue(any("Acme" in m for m in controler_vue(vue, config, None)))


if __name__ == "__main__":
    unittest.main()
