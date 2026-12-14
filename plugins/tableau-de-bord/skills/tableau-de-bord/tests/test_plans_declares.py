"""Clé `plans` : spec et plan déclarés à n'importe quel chemin du repo (specs et plans hors de docs/superpowers)."""
import json
import tempfile
import unittest
from pathlib import Path

from tests.aide import repo_demo
from tdb.config import ErreurConfig, charger_config
from tdb.specs import lire_specs, plans_manquants

SPEC = """# Doxia : spécification

Texte.

## Questions ouvertes

- [ ] Modèle économique : gratuit, dons, abonnement ?
- [x] Juge de la phase 0 : Gemini
- [ ] Langues de la phase 1

## Autre section

- [ ] pas une question ouverte
"""

PLAN = """# Plan de la phase 0

## Lots

- [x] Lot 1 : socle
- [x] Lot 2 : interrogation
- [ ] Lot 3 : campagne
- [ ] Lot 4 : rapport
"""


class TestConfigPlans(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = repo_demo(Path(self.tmp.name) / "projet", [("init", {"a.txt": "a"})])

    def charger(self, yaml_plans: str):
        f = self.repo / ".claude" / "tableau-de-bord.yaml"
        f.parent.mkdir(exist_ok=True)
        f.write_text("nom: p\n" + yaml_plans, encoding="utf-8")
        return charger_config(self.repo)

    def test_absente_donne_liste_vide(self):
        self.assertEqual(self.charger("").plans, [])

    def test_spec_et_plan(self):
        c = self.charger("plans:\n  - spec: docs/SPEC.md\n    plan: docs/PLAN.md\n  - spec: docs/B.md\n")
        self.assertEqual(c.plans, [{"spec": "docs/SPEC.md", "plan": "docs/PLAN.md"},
                                   {"spec": "docs/B.md", "plan": None}])

    def test_refus(self):
        for brut in ("plans: docs/SPEC.md\n",
                     "plans:\n  - plan: docs/PLAN.md\n",
                     "plans:\n  - spec: /etc/passwd\n",
                     "plans:\n  - spec: ../autre/SPEC.md\n",
                     "plans:\n  - spec: docs/SPEC.md\n    plan: 3\n"):
            with self.subTest(brut=brut), self.assertRaises(ErreurConfig) as e:
                self.charger(brut)
            self.assertEqual(e.exception.champ, "plans")


class TestLirePlansDeclares(unittest.TestCase):
    def lire(self, fichiers, declares):
        with tempfile.TemporaryDirectory() as t:
            racine = Path(t)
            for chemin, contenu in fichiers.items():
                (racine / chemin).parent.mkdir(parents=True, exist_ok=True)
                (racine / chemin).write_text(contenu, encoding="utf-8")
            return lire_specs(racine, [], declares=declares), plans_manquants(racine, declares)

    def test_avancement_et_points_ouverts(self):
        (specs, manquants) = self.lire({"docs/SPEC.md": SPEC, "docs/PLAN.md": PLAN},
                                       [{"spec": "docs/SPEC.md", "plan": "docs/PLAN.md"}])
        self.assertEqual(manquants, [])
        self.assertEqual(len(specs), 1)
        s = specs[0]
        self.assertEqual((s.fichier, s.titre, s.plan, s.faites, s.nb, s.etat),
                         ("docs/SPEC.md", "Doxia : spécification", "docs/PLAN.md", 2, 4, "en cours"))
        self.assertEqual(s.points_ouverts, ["Modèle économique : gratuit, dons, abonnement ?",
                                            "Langues de la phase 1"])

    def test_questions_ouvertes_du_plan_aussi(self):
        plan = PLAN + "\n## Points ouverts\n\n- [ ] Choisir l'hébergeur\n"
        (specs, _) = self.lire({"docs/SPEC.md": "# S\n", "docs/PLAN.md": plan},
                               [{"spec": "docs/SPEC.md", "plan": "docs/PLAN.md"}])
        self.assertEqual(specs[0].points_ouverts, ["Choisir l'hébergeur"])
        # Les cases des points ouverts ne comptent pas dans l'avancement du plan.
        self.assertEqual((specs[0].faites, specs[0].nb), (2, 4))

    def test_spec_sans_plan(self):
        (specs, _) = self.lire({"docs/SPEC.md": SPEC}, [{"spec": "docs/SPEC.md", "plan": None}])
        self.assertEqual((specs[0].etat, specs[0].nb, specs[0].plan), ("spec", 0, None))

    def test_toutes_cases_cochees_livree(self):
        plan = "# P\n\n- [x] a\n- [x] b\n"
        (specs, _) = self.lire({"docs/SPEC.md": "# S\n", "docs/PLAN.md": plan},
                               [{"spec": "docs/SPEC.md", "plan": "docs/PLAN.md"}])
        self.assertEqual(specs[0].etat, "livrée")

    def test_fichier_absent_signale_et_ignore(self):
        (specs, manquants) = self.lire({"docs/SPEC.md": "# S\n"},
                                       [{"spec": "docs/SPEC.md", "plan": "docs/PLAN.md"},
                                        {"spec": "docs/ABSENT.md", "plan": None}])
        self.assertEqual(manquants, ["docs/PLAN.md", "docs/ABSENT.md"])
        self.assertEqual([s.fichier for s in specs], ["docs/SPEC.md"])
        self.assertIsNone(specs[0].plan)

    def test_spec_superpowers_declaree_pas_en_double(self):
        chemin = "docs/superpowers/specs/2026-10-01-truc-design.md"
        (specs, _) = self.lire({chemin: "# T\n"}, [{"spec": chemin, "plan": None}])
        self.assertEqual([s.fichier for s in specs], [chemin])


class TestGenererAvecPlans(unittest.TestCase):
    def test_page_interne_et_vue_client_etanche(self):
        import generer
        from tests.test_generer import donnees, gh_absent
        yaml = ("vue_client: true\ndomaines_publics: [Code]\n"
                "plans:\n  - spec: docs/SPEC.md\n    plan: docs/PLAN.md\n  - spec: docs/ABSENT.md\n")
        with tempfile.TemporaryDirectory() as t:
            repo = repo_demo(Path(t) / "r", [("init", {".claude/tableau-de-bord.yaml": yaml,
                                                        "docs/SPEC.md": SPEC, "docs/PLAN.md": PLAN})])
            generer.generer(repo, executer=gh_absent, maintenant="2026-10-12 10:00")
            sortie = repo / ".claude" / "tableau-de-bord"
            interne = donnees((sortie / "interne.html").read_text(encoding="utf-8"))
            client = donnees((sortie / "client.html").read_text(encoding="utf-8"))
        self.assertEqual([(s["fichier"], s["faites"], s["nb"]) for s in interne["specs"]],
                         [("docs/SPEC.md", 2, 4)])
        self.assertIn("Langues de la phase 1", [p["texte"] for p in interne["points_ouverts"]])
        self.assertTrue(any("docs/ABSENT.md" in a for a in interne["reperes"]["avertissements"]))
        # Spécifications n'est pas un domaine public : rien de la spec ni de ses questions chez le client.
        self.assertEqual(client.get("specs", []), [])
        self.assertNotIn("Langues de la phase 1", json.dumps(client, ensure_ascii=False))


if __name__ == "__main__":
    unittest.main()
