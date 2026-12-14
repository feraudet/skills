import json
from dataclasses import replace
import unittest
from pathlib import Path

from tests.aide import repo_demo, ARTIFACT_CODE, ARTIFACT, DOSSIER_MAC, DOSSIER_LINUX  # noqa: F401  (met aussi scripts/ dans sys.path)
from tdb.config import Config
from tdb.documents import Document
from tdb.fil import Action
from tdb.git_source import Commit
from tdb.github import PR
from tdb.specs import Spec
from tdb.vues import CHAMPS_CLIENT, controler_fuites, controler_vue, vue_client, vue_interne

CONFIG = Config(racine=Path("/tmp/demo"), nom="Démo", interdits=["Acme"],
                domaines_publics={"Spécifications"},
                url_interne=f"{ARTIFACT}interne",
                url_client=f"{ARTIFACT}client")

SPECS = [
    Spec("docs/superpowers/specs/2026-10-01-a-design.md", "Spec A", "2026-10-01",
         "docs/superpowers/plans/2026-10-02-a.md", 3, 3, "livrée", 12, []),
    Spec("docs/superpowers/specs/2026-10-03-b-design.md", "Spec B", "2026-10-03",
         "docs/superpowers/plans/2026-10-04-b.md", 1, 4, "en cours", None, ["Ruling parqué"]),
    Spec("docs/superpowers/specs/2026-10-05-c-design.md", "Spec C", "2026-10-05",
         None, 0, 0, "spec", None, []),
]

FIL = [
    Action("2026-10-08", "Code", "Ajout du parseur", "https://github.com/x/y/commit/69f29bc",
           "commit", True),
    Action("2026-10-07", "Infra", "Rotation du secret interne", None, "journal", False),
]

DOCUMENTS = [
    Document("livrable", "Rapport public", None, "https://exemple.fr/rapport", "2026-10-06", True),
    Document("doc", "README privé", "README.md", None, "2026-10-05", True),
    Document("artifact", "Brouillon", None, f"{ARTIFACT}x", "2026-10-04", False),
]

PRS = [PR(12, "Spec A", "", "merged", "2026-10-02", "https://github.com/x/y/pull/12", "succès", "a"),
       PR(13, "Spec B", "", "open", "2026-10-08", "https://github.com/x/y/pull/13", "en cours", "b")]

COMMITS = [Commit("69f29bc0000000000000000000000000000000aa", "2026-10-08", "Ajout du parseur",
                  ["src/a.py"], False)]


def cles(valeur, prefixe=""):
    """Chemins des clés, les listes étant traversées sans index."""
    if isinstance(valeur, dict):
        for k, v in valeur.items():
            yield prefixe + k
            yield from cles(v, prefixe + k + ".")
    elif isinstance(valeur, list):
        for v in valeur:
            yield from cles(v, prefixe)


class TestVueClient(unittest.TestCase):
    def setUp(self):
        self.vue = vue_client(CONFIG, SPECS, FIL, DOCUMENTS, genere="2026-10-09 12:30")

    def test_vue_client_liste_blanche(self):
        permis = set(cles(CHAMPS_CLIENT))
        self.assertTrue(set(cles(self.vue)) <= permis, set(cles(self.vue)) - permis)
        self.assertEqual(set(self.vue), set(CHAMPS_CLIENT))
        self.assertEqual(self.vue["projet"], "Démo")
        self.assertEqual(self.vue["genere"], "2026-10-09 12:30")

    def test_action_non_publique_absente(self):
        titres = [a["titre"] for a in self.vue["fil"]]
        self.assertEqual(titres, ["Ajout du parseur"])
        self.assertEqual(set(self.vue["fil"][0]), {"date", "domaine", "titre"})

    def test_document_public_sans_url_absent(self):
        titres = [d["titre"] for d in self.vue["documents"]]
        self.assertEqual(titres, ["Rapport public"])

    def test_sans_specifications_public_ni_spec_ni_prochaine(self):
        config = Config(racine=Path("/tmp/demo"), nom="Démo", domaines_publics={"Code"})
        vue = vue_client(config, SPECS, FIL, DOCUMENTS, genere="2026-10-10 12:00")
        self.assertEqual((vue["specs"], vue["prochaines"]), ([], []))

    def test_prochaines(self):
        self.assertEqual(self.vue["prochaines"],
                         [{"titre": "Spec B", "etat": "en cours"},
                          {"titre": "Spec C", "etat": "spec"}])

    def test_vue_client_propre(self):
        self.assertEqual(controler_fuites(str(self.vue), CONFIG, "https://github.com/x/y"), [])


class TestOpenSpecVues(unittest.TestCase):
    OS = Spec("openspec/changes/x/proposal.md", "Mon change", "", "openspec/changes/x/plan.md",
              1, 3, "en cours", None, [], "openspec/changes/x/tasks.md")

    def test_client_sans_champ_interne(self):
        vue = vue_client(CONFIG, [self.OS], FIL, DOCUMENTS, "2026-10-09 12:30")
        self.assertEqual(vue["specs"], [{"titre": "Mon change", "etat": "en cours", "faites": 1, "nb": 3}])
        self.assertNotIn("openspec", str(vue))
        self.assertNotIn("tasks.md", str(vue))
        self.assertEqual(controler_vue(vue, CONFIG, "https://github.com/x/y"), [])

    def test_plans_non_termines_inclut_les_changes(self):
        vue = vue_interne(CONFIG, COMMITS, [self.OS], FIL, DOCUMENTS, PRS, [], branche="m", worktrees=[])
        self.assertEqual(vue["en_cours"]["taches"],
                         [{"titre": "Mon change", "plan": "openspec/changes/x/tasks.md", "faites": 1, "nb": 3}])

    def test_change_sans_plan_md_liste_via_tasks(self):
        s = Spec("openspec/changes/y/proposal.md", "Y", "", None, 0, 2, "plan", None, [], "openspec/changes/y/tasks.md")
        vue = vue_interne(CONFIG, COMMITS, [s], FIL, DOCUMENTS, PRS, [], branche="m", worktrees=[])
        self.assertEqual(len(vue["en_cours"]["taches"]), 1)


class TestVueInterne(unittest.TestCase):
    def test_sections(self):
        vue = vue_interne(CONFIG, COMMITS, SPECS, FIL, DOCUMENTS, PRS, ["gh absent"],
                          branche="master", worktrees=["/tmp/demo-wt"], genere="2026-10-09 12:30")
        self.assertEqual(set(vue), {"en_bref", "specs", "fil", "documents", "en_cours",
                                    "points_ouverts", "reperes", "markdown", "a_venir"})
        self.assertEqual(vue["markdown"], [])
        self.assertEqual(vue["en_bref"]["livrees"], 1)
        self.assertEqual(vue["en_bref"]["nb_specs"], 3)
        self.assertEqual(vue["en_bref"]["prs_ouvertes"], 1)
        self.assertEqual(vue["en_cours"]["worktrees"], ["/tmp/demo-wt"])
        self.assertEqual(len(vue["fil"]), 2)
        self.assertEqual(len(vue["documents"]), 3)
        self.assertIn("Ruling parqué", [p["texte"] for p in vue["points_ouverts"]])
        self.assertEqual(vue["reperes"]["avertissements"], ["gh absent"])

    def test_reperes_live(self):
        live = {"titre": "Trésorerie", "url": f"{ARTIFACT}LiveLiveLiveLive01",
                "sources": [{"id": "solde", "titre": "Solde", "description": "", "connecteur": "Compta",
                             "outil": "get_context", "args": {"company_id": 4242}}],
                "indicateurs": []}
        vue = vue_interne(replace(CONFIG, live=live), COMMITS, SPECS, FIL, DOCUMENTS, PRS, [],
                          branche="m", worktrees=[])
        self.assertEqual(vue["reperes"]["live"],
                         {"url": f"{ARTIFACT}LiveLiveLiveLive01",
                          "titre": "Trésorerie", "sources": ["Solde"]})
        brut = json.dumps(vue["reperes"], ensure_ascii=False)
        self.assertNotIn("Compta", brut)
        self.assertNotIn("company_id", brut)
        sans = vue_interne(CONFIG, COMMITS, SPECS, FIL, DOCUMENTS, PRS, [], branche="m", worktrees=[])
        self.assertNotIn("live", sans["reperes"])

    def test_markdown_dans_la_vue_interne(self):
        md = [{"chemin": "openspec/changes/x/proposal.md", "change": "x", "taille": 3,
               "texte": "# A", "tronque": False}]
        vue = vue_interne(CONFIG, COMMITS, SPECS, FIL, DOCUMENTS, PRS, [], branche="m",
                          worktrees=[], markdown=md)
        self.assertEqual(vue["markdown"], md)
        client = vue_client(replace(CONFIG, domaines_publics={"Spécifications", "Code", "Infra"}),
                            SPECS, FIL, DOCUMENTS, "2026-10-09 12:30")
        self.assertNotIn("markdown", client)
        self.assertNotIn("proposal.md", str(client))


class TestFuites(unittest.TestCase):
    def test_fuite_chemin(self):
        for texte in (f"voir {DOSSIER_MAC}alice/x", f"dans {DOSSIER_LINUX}demo", "voir ~/notes"):
            self.assertTrue(controler_fuites(texte, CONFIG, None), texte)

    def test_fuite_mail(self):
        self.assertTrue(controler_fuites("écrire à demo@example.com", CONFIG, None))

    def test_fuite_hash(self):
        for texte in ("commit a1b2c3d", "voir 69f29bc"):
            self.assertTrue(controler_fuites(texte, CONFIG, None), texte)

    def test_fuite_mot_interdit(self):
        self.assertTrue(controler_fuites("Mission chez ACME", CONFIG, None))

    def test_fuite_url_repo(self):
        self.assertTrue(controler_fuites("voir https://github.com/x/y/pull/3", CONFIG,
                                         "https://github.com/x/y"))

    def test_texte_propre(self):
        self.assertEqual(controler_fuites("Spec livrée le 2026-10-09", CONFIG, None), [])

    def test_pas_de_faux_hash(self):
        for texte in ("2026-10-09", "12:30", "1.14.1", "1234567", "deadbeef", "Décision"):
            self.assertEqual(controler_fuites(texte, CONFIG, None), [], texte)

    def test_hash_colle_a_une_lettre(self):
        self.assertTrue(controler_fuites("v1.2-3-g69f29bc", CONFIG, None))

    def test_identifiant_artifact_pas_un_hash(self):
        # Faux positif connu : « 7196CF1 » dans Tz4MkWq7196CF1RbVnx8Ye.
        url = f"{ARTIFACT}Tz4MkWq7196CF1RbVnx8Ye"
        self.assertEqual(controler_fuites(f"voir {url}", CONFIG, None), [])
        self.assertEqual(controler_fuites(f"{ARTIFACT_CODE}Tz4MkWq7196CF1RbVnx8Ye", CONFIG, None), [])
        self.assertTrue(controler_fuites(f"voir {url} et 69f29bc", CONFIG, None))

    def test_hash_majuscules(self):
        self.assertTrue(controler_fuites("voir 69F29BC", CONFIG, None))

    def test_url_repo_normalisee(self):
        url = "https://github.com/x/y.git"
        self.assertTrue(controler_fuites("voir https://github.com/X/Y/pull/3", CONFIG, url))
        self.assertTrue(controler_fuites("le repo x/y", CONFIG, url))
        self.assertTrue(controler_fuites("voir https://github.com/x/y", CONFIG, "https://github.com/x/y/"))

    def test_mot_interdit_sans_accent(self):
        config = Config(racine=Path("/tmp/demo"), nom="Démo", interdits=["Élodie"])
        self.assertTrue(controler_fuites("elodie/branche", config, None))

    def test_chemin_casse(self):
        self.assertTrue(controler_fuites(f"voir {DOSSIER_MAC.lower()}alice", CONFIG, None))
        self.assertTrue(controler_fuites("voir /HOME/demo", CONFIG, None))

    def test_mail_encode(self):
        self.assertTrue(controler_fuites("mailto:alice%40example.com", CONFIG, None))

    def test_url_de_la_vue_interne(self):
        config = Config(racine=Path("/tmp/demo"), nom="Démo",
                        url_interne=f"{ARTIFACT}InTeRnOpQrStUvWxYzKl")
        self.assertTrue(controler_fuites(f"voir {ARTIFACT}InTeRnOpQrStUvWxYzKl", config, None))
        self.assertTrue(controler_fuites("id InTeRnOpQrStUvWxYzKl", config, None))
        self.assertEqual(controler_fuites("rien", config, None), [])


class TestPointsOuverts(unittest.TestCase):
    def test_points_ouverts_hors_du_fil(self):
        fil = FIL + [Action("2026-10-06", "points-ouverts", "Choisir l'hébergeur", None, "journal", True)]
        interne = vue_interne(CONFIG, COMMITS, SPECS, fil, DOCUMENTS, PRS, [], branche="master",
                              worktrees=[], genere="2026-10-09 12:30")
        self.assertIn("Choisir l'hébergeur", [p["texte"] for p in interne["points_ouverts"]])
        self.assertNotIn("points-ouverts", [a["domaine"] for a in interne["fil"]])
        client = vue_client(CONFIG, SPECS, fil, DOCUMENTS, genere="2026-10-09 12:30")
        self.assertNotIn("Choisir l'hébergeur", [a["titre"] for a in client["fil"]])


class TestControlerVue(unittest.TestCase):
    def test_vue_echappee(self):
        config = Config(racine=Path("/tmp/demo"), nom="Démo", interdits=["Élodie"])
        vue = {"projet": "Démo", "specs": [{"titre": "Chez Élodie", "etat": "spec",
                                            "faites": 0, "nb": 0}]}
        # Échappé en JSON, le mot passe le contrôle du texte brut...
        self.assertEqual(controler_fuites(json.dumps(vue, ensure_ascii=True), config, None), [])
        # ...mais pas celui de la vue décodée, qui fait foi.
        self.assertTrue(controler_vue(vue, config, None))

    def test_vue_propre(self):
        vue = vue_client(CONFIG, SPECS, FIL, DOCUMENTS, genere="2026-10-09 12:30")
        self.assertEqual(controler_vue(vue, CONFIG, "https://github.com/x/y"), [])


if __name__ == "__main__":
    unittest.main()


class TestSuiviOpenSpecVues(unittest.TestCase):
    S = Spec("openspec/changes/x/proposal.md", "Mon change", "", None, 1, 3, "en cours", None, [],
             "openspec/changes/x/tasks.md",
             groupes=[{"titre": "1. Premier", "faites": 1, "nb": 3}],
             questions=["Qui valide ? Secret-Interne"],
             capacites=[{"nom": "cap-a", "requirements": 2, "scenarios": 3}],
             validite={"etat": "ko", "erreur": "Erreur interne-secrete"})

    def test_interne_porte_les_donnees(self):
        vue = vue_interne(CONFIG, COMMITS, [self.S], FIL, DOCUMENTS, PRS, [], branche="m", worktrees=[])
        self.assertEqual(vue["specs"][0]["groupes"][0]["titre"], "1. Premier")
        self.assertEqual(vue["specs"][0]["capacites"][0]["nom"], "cap-a")
        self.assertEqual(vue["specs"][0]["validite"]["etat"], "ko")
        self.assertIn({"texte": "Qui valide ? Secret-Interne", "source": "openspec/changes/x/design.md"},
                      vue["points_ouverts"])

    def test_client_sans_aucune_donnee_de_suivi(self):
        for publics in (set(), {"Spécifications"}):
            vue = vue_client(replace(CONFIG, domaines_publics=publics),
                             [self.S], FIL, DOCUMENTS, "2026-10-09 12:30")
            texte = str(vue)
            for interdit in ("Premier", "Secret-Interne", "cap-a", "interne-secrete", "design.md", "groupes"):
                self.assertNotIn(interdit, texte)
            self.assertEqual(controler_vue(vue, CONFIG, "https://github.com/x/y"), [])
