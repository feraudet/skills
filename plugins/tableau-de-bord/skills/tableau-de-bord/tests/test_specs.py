import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from tests.aide import repo_demo  # noqa: F401  (met aussi scripts/ dans sys.path)
from tdb.specs import lire_specs

SPEC = "docs/superpowers/specs/2026-10-01-truc-design.md"
PLAN = "docs/superpowers/plans/2026-10-02-truc.md"


def plan_avec(cases: str) -> str:
    return f"# Plan\n\nSpec : {SPEC}\n\n{cases}\n"


class TestSpecs(unittest.TestCase):
    def lire(self, fichiers, prs=()):
        with tempfile.TemporaryDirectory() as t:
            racine = Path(t)
            for chemin, contenu in fichiers.items():
                (racine / chemin).parent.mkdir(parents=True, exist_ok=True)
                (racine / chemin).write_text(contenu, encoding="utf-8")
            specs = lire_specs(racine, list(prs))
        self.assertEqual(len(specs), 1)
        return specs[0]

    def test_spec_seule(self):
        s = self.lire({SPEC: "# Le truc\n\ntexte\n"})
        self.assertEqual((s.etat, s.titre, s.date, s.plan, s.nb), ("spec", "Le truc", "2026-10-01", None, 0))

    def test_titre_par_defaut_nom_de_fichier(self):
        s = self.lire({SPEC: "pas de titre\n"})
        self.assertEqual(s.titre, "2026-10-01-truc-design.md")

    def test_plan_sans_case_cochee(self):
        s = self.lire({SPEC: "# T\n", PLAN: plan_avec("- [ ] a\n- [ ] b")})
        self.assertEqual((s.etat, s.plan, s.faites, s.nb), ("plan", PLAN, 0, 2))

    def test_plan_trouve_par_le_nom(self):
        s = self.lire({SPEC: "# T\n", PLAN: "# Plan\n\n- [ ] a\n"})
        self.assertEqual(s.plan, PLAN)

    def test_en_cours_par_cases(self):
        s = self.lire({SPEC: "# T\n", PLAN: plan_avec("- [x] a\n- [x] b\n- [ ] c\n- [ ] d\n- [ ] e")})
        self.assertEqual((s.etat, s.faites, s.nb), ("en cours", 2, 5))

    def test_en_cours_par_ledger(self):
        plan = plan_avec("### Task 1\n\n### Task 2\n\n### Task 3\n")
        ledger = f"# SDD ledger \u2014 plan: /abs/{PLAN}\n\nTask 1: complete (abc)\n"
        s = self.lire({SPEC: "# T\n", PLAN: plan, ".superpowers/sdd/x/progress.md": ledger})
        self.assertEqual((s.etat, s.faites, s.nb), ("en cours", 1, 3))

    def test_livree_toutes_cases(self):
        s = self.lire({SPEC: "# T\n", PLAN: plan_avec("- [x] a\n- [x] b")})
        self.assertEqual((s.etat, s.faites, s.nb), ("livrée", 2, 2))

    def test_livree_par_pr_mergee(self):
        pr = SimpleNamespace(titre="Truc", corps=f"Livre {PLAN}", numero=7)
        s = self.lire({SPEC: "# T\n", PLAN: plan_avec("- [ ] a")}, [pr])
        self.assertEqual((s.etat, s.pr), ("livrée", 7))

    def test_pr_qui_cite_une_autre_spec_au_nom_proche(self):
        spec = "docs/superpowers/specs/truc.md"
        autre = SimpleNamespace(titre="Autre", corps="Livre docs/superpowers/specs/autre-truc.md", numero=8)
        self.assertEqual(self.lire({spec: "# T\n"}, [autre]).etat, "spec")
        exacte = SimpleNamespace(titre="Truc", corps="Livre (truc.md)", numero=9)
        self.assertEqual(self.lire({spec: "# T\n"}, [exacte]).pr, 9)

    def test_rulings_du_ledger(self):
        ledger = f"# SDD ledger \u2014 plan: {PLAN}\n\nRuling: garder le format\nTask 1: complete\n"
        s = self.lire({SPEC: "# T\n", PLAN: plan_avec("- [ ] a"), ".superpowers/sdd/x/progress.md": ledger})
        self.assertEqual(s.points_ouverts, ["garder le format"])


if __name__ == "__main__":
    unittest.main()


CH = "openspec/changes/ajout-truc"


class TestSpecsOpenSpec(unittest.TestCase):
    def lire(self, fichiers, prs=(), ouvertes=()):
        with tempfile.TemporaryDirectory() as t:
            racine = Path(t)
            for chemin, contenu in fichiers.items():
                (racine / chemin).parent.mkdir(parents=True, exist_ok=True)
                (racine / chemin).write_text(contenu, encoding="utf-8")
            return lire_specs(racine, list(prs), list(ouvertes))

    def test_titre_du_premier_titre_de_proposal(self):
        [s] = self.lire({f"{CH}/proposal.md": "# Ajouter le truc\n\n## Why\n", f"{CH}/tasks.md": "- [ ] a\n"})
        self.assertEqual((s.titre, s.fichier), ("Ajouter le truc", f"{CH}/proposal.md"))

    def test_titre_generique_ou_absent_prend_le_nom_du_change(self):
        for texte in ("# Proposal\n\n## Why\n", "pas de titre\n"):
            [s] = self.lire({f"{CH}/proposal.md": texte})
            self.assertEqual(s.titre, "ajout-truc")

    def test_etats_par_cases(self):
        cas = [("- [ ] a\n- [ ] b\n", "plan", 0, 2),
               ("- [x] a\n  - [ ] b\n", "en cours", 1, 2),
               ("- [x] a\n- [X] b\n", "livrée", 2, 2)]
        for tasks, etat, faites, nb in cas:
            [s] = self.lire({f"{CH}/proposal.md": "# T\n", f"{CH}/tasks.md": tasks})
            self.assertEqual((s.etat, s.faites, s.nb), (etat, faites, nb), tasks)

    def test_sans_tasks_etat_spec(self):
        [s] = self.lire({f"{CH}/proposal.md": "# T\n"})
        self.assertEqual((s.etat, s.nb, s.plan), ("spec", 0, None))

    def test_liens_plan_md_et_tasks(self):
        [s] = self.lire({f"{CH}/proposal.md": "# T\n", f"{CH}/tasks.md": "- [ ] a\n", f"{CH}/plan.md": "# P\n"})
        self.assertEqual(s.plan, f"{CH}/plan.md")
        self.assertEqual(s.suivi, f"{CH}/tasks.md")

    def test_change_archive_n_est_pas_livre(self):
        """Archivé = spec archivée, pas code livré : état « archivée », décompte réel des cases."""
        arch = "openspec/changes/archive/2026-09-30-vieux"
        [s] = self.lire({f"{arch}/proposal.md": "# Vieux\n", f"{arch}/tasks.md": "- [ ] a\n- [x] b\n"})
        self.assertEqual((s.etat, s.date, s.titre, s.fichier), ("archivée", "2026-09-30", "Vieux", f"{arch}/proposal.md"))
        self.assertEqual((s.nom, s.faites, s.nb), ("vieux", 1, 2))

    def test_archive_n_est_pas_un_change_actif(self):
        arch = "openspec/changes/archive/2026-09-30-vieux"
        specs = self.lire({f"{arch}/proposal.md": "# Vieux\n", f"{CH}/proposal.md": "# Neuf\n"})
        self.assertEqual(sorted(s.titre for s in specs), ["Neuf", "Vieux"])

    def test_pr_ouverte_citant_le_change(self):
        pr = SimpleNamespace(titre="Truc", corps=f"Voir {CH}/proposal.md", numero=5, branche="x")
        [s] = self.lire({f"{CH}/proposal.md": "# T\n", f"{CH}/tasks.md": "- [ ] a\n"}, ouvertes=[pr])
        self.assertEqual((s.pr, s.etat), (5, "plan"))

    def test_pr_par_nom_de_branche(self):
        pr = SimpleNamespace(titre="Autre", corps="", numero=6, branche="feat/ajout-truc")
        [s] = self.lire({f"{CH}/proposal.md": "# T\n"}, ouvertes=[pr])
        self.assertEqual(s.pr, 6)

    def test_pr_sans_rapport(self):
        pr = SimpleNamespace(titre="Autre", corps="Voir openspec/changes/ajout-truc-deux", numero=7, branche="y")
        [s] = self.lire({f"{CH}/proposal.md": "# T\n"}, ouvertes=[pr])
        self.assertIsNone(s.pr)

    def test_les_deux_sources_coexistent(self):
        specs = self.lire({SPEC: "# A\n", f"{CH}/proposal.md": "# B\n"})
        self.assertEqual(sorted(s.titre for s in specs), ["A", "B"])


class TestSpecsHorsDuRepo(unittest.TestCase):
    """Revue de sécurité du 2026-10-10 : rien lu hors du repo, ni fichier spécial, ni fichier énorme."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.racine = Path(self.tmp.name) / "repo"
        self.dehors = Path(self.tmp.name) / "dehors"
        self.dehors.mkdir()
        (self.dehors / "proposal.md").write_text("# Secret d'ailleurs\n", encoding="utf-8")
        (self.dehors / "tasks.md").write_text("- [x] a\n", encoding="utf-8")

    def test_dossier_de_change_lien_vers_l_exterieur_ignore(self):
        (self.racine / "openspec/changes/archive").mkdir(parents=True)
        (self.racine / "openspec/changes/fuite").symlink_to(self.dehors, target_is_directory=True)
        (self.racine / "openspec/changes/archive/2026-01-01-fuite").symlink_to(
            self.dehors, target_is_directory=True)
        self.assertEqual(lire_specs(self.racine, []), [])

    def test_fichiers_liens_vers_l_exterieur_ignores(self):
        ch = self.racine / CH
        ch.mkdir(parents=True)
        (ch / "proposal.md").symlink_to(self.dehors / "proposal.md")
        self.assertEqual(lire_specs(self.racine, []), [])
        (ch / "proposal.md").unlink()
        (ch / "proposal.md").write_text("# Propre\n", encoding="utf-8")
        (ch / "tasks.md").symlink_to(self.dehors / "tasks.md")
        [s] = lire_specs(self.racine, [])
        self.assertEqual((s.titre, s.nb, s.suivi), ("Propre", 0, None))
        specs = self.racine / "docs/superpowers/specs"
        specs.mkdir(parents=True)
        (specs / "2026-01-01-x.md").symlink_to(self.dehors / "proposal.md")
        self.assertEqual([s.titre for s in lire_specs(self.racine, [])], ["Propre"])

    def test_lien_interne_au_repo_accepte(self):
        ch = self.racine / CH
        ch.mkdir(parents=True)
        (self.racine / "vrai.md").write_text("# Dedans\n", encoding="utf-8")
        (ch / "proposal.md").symlink_to(self.racine / "vrai.md")
        self.assertEqual([s.titre for s in lire_specs(self.racine, [])], ["Dedans"])

    def test_fifo_ignore(self):
        import os
        plans = self.racine / "docs/superpowers/plans"
        plans.mkdir(parents=True)
        os.mkfifo(plans / "2026-01-01-x.md")  # lu, il bloquerait la génération pour toujours
        (self.racine / "docs/superpowers/specs").mkdir(parents=True)
        (self.racine / SPEC).write_text("# A\n", encoding="utf-8")
        [s] = lire_specs(self.racine, [])
        self.assertIsNone(s.plan)

    def test_fichier_enorme_lu_en_partie(self):
        from unittest import mock
        ch = self.racine / CH
        ch.mkdir(parents=True)
        (ch / "proposal.md").write_text("# T\n", encoding="utf-8")
        (ch / "tasks.md").write_text("- [x] a\n" * 10 + "- [ ] b\n" * 10, encoding="utf-8")
        with mock.patch("tdb.specs.TAILLE_MAX", 8 * 10):
            [s] = lire_specs(self.racine, [])
        self.assertEqual((s.faites, s.nb), (10, 10))
