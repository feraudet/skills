import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tests.aide import repo_demo, ARTIFACT
from tdb.config import DOMAINES_DEFAUT, ErreurConfig, charger_config


class TestConfig(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = repo_demo(Path(self.tmp.name) / "projet", [("init", {"a.txt": "a"})])

    def ecrire_yaml(self, contenu: str):
        f = self.repo / ".claude" / "tableau-de-bord.yaml"
        f.parent.mkdir(exist_ok=True)
        f.write_text(contenu, encoding="utf-8")

    def test_sans_fichier_donne_les_defauts(self):
        c = charger_config(self.repo)
        self.assertEqual(c.nom, self.repo.name)
        self.assertEqual(c.domaines_publics, set())
        self.assertEqual(c.domaines, DOMAINES_DEFAUT)
        self.assertIsNone(c.url_interne)

    def test_vue_client_fausse_par_defaut(self):
        self.assertIs(charger_config(self.repo).vue_client, False)

    def test_vue_client_explicite(self):
        self.assertIs(charger_config(self.repo).vue_client_explicite, False)
        for valeur in ("true", "false"):
            self.ecrire_yaml(f"vue_client: {valeur}\n")
            self.assertIs(charger_config(self.repo).vue_client_explicite, True)

    def test_vue_client_vraie_explicite(self):
        self.ecrire_yaml("vue_client: true\ndomaines_publics: [Code]\n")
        c = charger_config(self.repo)
        self.assertIs(c.vue_client, True)
        self.assertEqual(c.domaines_publics, {"Code"})

    def test_vue_client_booleen_seulement(self):
        for valeur in ("'non'", "1", "null", "[]"):
            self.ecrire_yaml(f"vue_client: {valeur}\n")
            with self.assertRaises(ErreurConfig) as e:
                charger_config(self.repo)
            self.assertEqual(e.exception.champ, "vue_client")

    def test_interdits_textes_seulement(self):
        # YAML lit `no`, `on`, `~` comme booléen ou null : le mot était sauté sans bruit.
        for valeur in ("[no]", "[on]", "[~]", "['']", "[[a]]"):
            self.ecrire_yaml(f"vue_client: true\ninterdits: {valeur}\n")
            with self.assertRaises(ErreurConfig) as e:
                charger_config(self.repo)
            self.assertEqual(e.exception.champ, "interdits", valeur)
        self.ecrire_yaml("vue_client: true\ninterdits: ['no', 1234]\n")
        self.assertEqual(charger_config(self.repo).interdits, ["no", "1234"])

    def test_titres_artifacts(self):
        self.assertEqual(charger_config(self.repo).titres_artifacts, {})
        url = f"{ARTIFACT}Kq3VnTr8LmWx2ZpYbHs4Dc"
        self.ecrire_yaml(f"titres_artifacts:\n  {url}: Mon deck\n")
        self.assertEqual(charger_config(self.repo).titres_artifacts, {url: "Mon deck"})
        for valeur in ("[a]", "x", f"{{{url}: ''}}", f"{{{url}: 12}}", f"{{{url}: null}}", "{'': t}"):
            self.ecrire_yaml(f"titres_artifacts: {valeur}\n")
            with self.assertRaises(ErreurConfig) as e:
                charger_config(self.repo)
            self.assertEqual(e.exception.champ, "titres_artifacts", valeur)

    def test_sans_vue_client_ignore_les_champs_client(self):
        self.ecrire_yaml("vue_client: false\ndomaines_publics: [Inconnu, points-ouverts]\n"
                         "documents_publics: [x]\ninterdits: [acme]\n"
                         "artifacts: {interne: 'https://x/i', client: 'https://x/c'}\n")
        c = charger_config(self.repo)
        self.assertFalse(c.vue_client)
        self.assertEqual((c.domaines_publics, c.documents_publics, c.interdits, c.url_client),
                         (set(), [], [], None))
        self.assertEqual(c.url_interne, "https://x/i")
        self.ecrire_yaml("vue_client: false\nartifacts: {interne: 'https://x/i'}\n")
        self.assertFalse(charger_config(self.repo).vue_client)

    def test_regles_du_yaml_passent_avant_les_defauts(self):
        self.ecrire_yaml(
            "vue_client: true\nregles:\n  - {motif: 'app/**', domaine: Code}\n"
            "domaines_publics: [Livraison]\n"
            "artifacts: {interne: 'https://x/i', client: 'https://x/c'}\n"
            "depuis: 2026-01-01\n")
        c = charger_config(self.repo)
        self.assertEqual(c.regles[0], ("app/**", "Code"))
        self.assertEqual(c.regles[1], ("docs/superpowers/specs/**", "Spécifications"))
        self.assertEqual(c.domaines_publics, {"Livraison"})
        self.assertEqual((c.url_interne, c.url_client), ("https://x/i", "https://x/c"))
        self.assertEqual(c.depuis, "2026-01-01")

    def test_domaine_public_inconnu_leve_une_erreur(self):
        self.ecrire_yaml("vue_client: true\ndomaines_publics: [Inexistant]\n")
        with self.assertRaises(ErreurConfig) as e:
            charger_config(self.repo)
        self.assertEqual(e.exception.champ, "domaines_publics")

    def test_domaines_du_yaml_filtrent_les_regles_par_defaut(self):
        self.ecrire_yaml("domaines: [A, B]\n")
        c = charger_config(self.repo)
        self.assertEqual(c.domaines, ["A", "B"])
        self.assertTrue({d for _, d in c.regles} <= {"A", "B"})
        self.assertEqual(c.regles[-1], ("**", "B"))

    def test_regle_avec_domaine_inconnu_leve_une_erreur(self):
        self.ecrire_yaml("regles:\n  - {motif: 'x/**', domaine: Nulle part}\n")
        with self.assertRaises(ErreurConfig) as e:
            charger_config(self.repo)
        self.assertEqual(e.exception.champ, "regles")

    def test_points_ouverts_jamais_domaine_du_fil(self):
        self.ecrire_yaml("domaines: [A, points-ouverts]\n")
        self.assertEqual(charger_config(self.repo).domaines, ["A"])
        self.ecrire_yaml("vue_client: true\ndomaines_publics: [points-ouverts]\n")
        with self.assertRaises(ErreurConfig) as e:
            charger_config(self.repo)
        self.assertEqual(e.exception.champ, "domaines_publics")

    def test_tdb_config_donne_le_chemin_du_yaml(self):
        self.ecrire_yaml("nom: Dans le repo\n")
        autre = Path(self.tmp.name) / "ailleurs.yaml"
        autre.write_text("nom: Hors du repo\n", encoding="utf-8")
        with mock.patch.dict(os.environ, {"TDB_CONFIG": str(autre)}):
            self.assertEqual(charger_config(self.repo).nom, "Hors du repo")
        with mock.patch.dict(os.environ, {"TDB_CONFIG": ""}):
            self.assertEqual(charger_config(self.repo).nom, "Dans le repo")


if __name__ == "__main__":
    unittest.main()
