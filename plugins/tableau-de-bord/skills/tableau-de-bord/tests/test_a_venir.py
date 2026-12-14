"""Section « À venir » : projets prévus, déclarés dans le yaml (clé `a_venir`)."""
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from tests.aide import repo_demo, ARTIFACT
from tdb.config import ErreurConfig, charger_config
from tdb.vues import CHAMPS_CLIENT, controler_vue, vue_client, vue_interne

MODELES = Path(__file__).resolve().parent.parent / "modeles"


class TestConfigAVenir(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = repo_demo(Path(self.tmp.name) / "projet", [("init", {"a.txt": "a"})])

    def ecrire_yaml(self, contenu: str):
        f = self.repo / ".claude" / "tableau-de-bord.yaml"
        f.parent.mkdir(exist_ok=True)
        f.write_text(contenu, encoding="utf-8")

    def test_absent_donne_une_liste_vide(self):
        self.assertEqual(charger_config(self.repo).a_venir, [])

    def test_lecture_avec_valeurs_par_defaut(self):
        self.ecrire_yaml(
            "a_venir:\n"
            "- titre: Livret de visite\n"
            "  etat: en cours\n"
            "  resume: 32 pages, une pièce par double page\n"
            f"  lien: {ARTIFACT}AbCdEfGhIjKlMnOpQr\n"
            "  public: true\n"
            "- titre: Raconter le projet\n")
        a = charger_config(self.repo).a_venir
        self.assertEqual(a[0], {"titre": "Livret de visite", "etat": "en cours",
                                "resume": "32 pages, une pièce par double page",
                                "lien": f"{ARTIFACT}AbCdEfGhIjKlMnOpQr",
                                "public": True})
        self.assertEqual(a[1], {"titre": "Raconter le projet", "etat": "idée",
                                "resume": "", "lien": None, "public": False})

    def test_erreurs(self):
        cas = [
            "a_venir: oui\n",
            "a_venir:\n- 12\n",
            "a_venir:\n- etat: idée\n",
            "a_venir:\n- titre: '  '\n",
            "a_venir:\n- titre: A\n  lien: ftp://x\n",
            "a_venir:\n- titre: A\n  public: 'true'\n",
            "a_venir:\n- titre: A\n  etat: 3\n",
        ]
        for contenu in cas:
            with self.subTest(contenu=contenu):
                self.ecrire_yaml(contenu)
                with self.assertRaises(ErreurConfig) as e:
                    charger_config(self.repo)
                self.assertEqual(e.exception.champ, "a_venir")


class TestVuesAVenir(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        repo = repo_demo(Path(self.tmp.name) / "projet", [("init", {"a.txt": "a"})])
        self.config = replace(charger_config(repo), interdits=["Acme"], a_venir=[
            {"titre": "Livret de visite", "etat": "en cours", "resume": "32 pages",
             "lien": f"{ARTIFACT}AbCdEfGhIjKlMnOpQr", "public": True},
            {"titre": "Projet secret", "etat": "idée", "resume": "coût interne 3,75 €",
             "lien": None, "public": False},
        ])

    def test_vue_interne_montre_tout(self):
        v = vue_interne(self.config, [], [], [], [], [], [], "main", [], genere="x")
        self.assertEqual([p["titre"] for p in v["a_venir"]], ["Livret de visite", "Projet secret"])

    def test_vue_client_ne_montre_que_les_projets_publics(self):
        v = vue_client(self.config, [], [], [], genere="x")
        self.assertEqual(v["a_venir"], [{"titre": "Livret de visite", "etat": "en cours",
                                         "resume": "32 pages",
                                         "lien": f"{ARTIFACT}AbCdEfGhIjKlMnOpQr"}])
        self.assertNotIn("Projet secret", str(v))
        self.assertNotIn("3,75", str(v))

    def test_liste_blanche(self):
        self.assertEqual(set(CHAMPS_CLIENT["a_venir"][0]), {"titre", "etat", "resume", "lien"})

    def test_mot_interdit_dans_un_projet_public_bloque(self):
        config = replace(self.config, a_venir=[{"titre": "Offre Acme", "etat": "idée",
                                                "resume": "", "lien": None, "public": True}])
        fuites = controler_vue(vue_client(config, [], [], [], genere="x"), config, None)
        self.assertTrue(any("Acme" in f for f in fuites))

    def test_gabarits_ont_la_section(self):
        for nom in ("interne.html", "client.html"):
            with self.subTest(nom=nom):
                texte = (MODELES / nom).read_text(encoding="utf-8")
                self.assertIn("'avenir'", texte)
                self.assertIn("D.a_venir", texte)


if __name__ == "__main__":
    unittest.main()
