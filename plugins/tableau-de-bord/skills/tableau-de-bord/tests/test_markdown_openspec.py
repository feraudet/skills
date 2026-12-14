"""Section « Spec OpenSpec » : les fichiers markdown des changes actifs, vue interne seulement."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tests.aide import repo_demo  # noqa: F401  (met aussi scripts/ dans sys.path)
from tdb import specs as module_specs
from tdb.specs import lire_markdown_openspec, lire_specs

CH = "openspec/changes/ajout-truc"


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.racine = Path(self.tmp.name) / "repo"
        self.racine.mkdir()

    def ecrire(self, fichiers: dict[str, str | bytes]):
        for chemin, contenu in fichiers.items():
            cible = self.racine / chemin
            cible.parent.mkdir(parents=True, exist_ok=True)
            if isinstance(contenu, bytes):
                cible.write_bytes(contenu)
            else:
                cible.write_text(contenu, encoding="utf-8")

    def chemins(self):
        return [f["chemin"] for f in lire_markdown_openspec(self.racine)]


class TestOrdre(Base):
    def test_ordre_des_fichiers_d_un_change(self):
        self.ecrire({f"{CH}/plan.md": "# P\n", f"{CH}/tasks.md": "- [ ] a\n",
                     f"{CH}/specs/b-cap/spec.md": "# B\n", f"{CH}/specs/a-cap/spec.md": "# A\n",
                     f"{CH}/design.md": "# D\n", f"{CH}/proposal.md": "# Prop\n",
                     f"{CH}/notes.md": "# hors liste\n"})
        self.assertEqual(self.chemins(), [f"{CH}/proposal.md", f"{CH}/design.md",
                                          f"{CH}/specs/a-cap/spec.md", f"{CH}/specs/b-cap/spec.md",
                                          f"{CH}/tasks.md", f"{CH}/plan.md"])

    def test_seulement_les_fichiers_presents(self):
        self.ecrire({f"{CH}/proposal.md": "# Prop\n", f"{CH}/tasks.md": "- [ ] a\n"})
        self.assertEqual(self.chemins(), [f"{CH}/proposal.md", f"{CH}/tasks.md"])

    def test_archives_exclues_specs_courantes_a_la_fin(self):
        self.ecrire({f"{CH}/proposal.md": "# Prop\n",
                     "openspec/changes/archive/2026-09-01-vieux/proposal.md": "# Vieux\n",
                     "openspec/specs/zeta/spec.md": "# Z\n", "openspec/specs/alpha/spec.md": "# A\n",
                     "openspec/specs/.gitkeep": ""})
        self.assertEqual(self.chemins(), [f"{CH}/proposal.md", "openspec/specs/alpha/spec.md",
                                          "openspec/specs/zeta/spec.md"])

    def test_change_sans_proposal_ignore(self):
        self.ecrire({"openspec/changes/sans/tasks.md": "- [ ] a\n"})
        self.assertEqual(self.chemins(), [])

    def test_sans_openspec_liste_vide(self):
        self.assertEqual(lire_markdown_openspec(self.racine), [])

    def test_champs_d_une_entree(self):
        self.ecrire({f"{CH}/proposal.md": "# Prop é\n"})
        [f] = lire_markdown_openspec(self.racine)
        self.assertEqual(f, {"chemin": f"{CH}/proposal.md", "change": "ajout-truc",
                             "taille": len("# Prop é\n".encode()), "texte": "# Prop é\n",
                             "tronque": False})

    def test_spec_courante_sans_change(self):
        self.ecrire({"openspec/specs/alpha/spec.md": "# A\n"})
        [f] = lire_markdown_openspec(self.racine)
        self.assertEqual(f["change"], "")


class TestSurete(Base):
    def test_lien_vers_l_exterieur_ignore(self):
        dehors = Path(self.tmp.name) / "dehors"
        (dehors / "cap").mkdir(parents=True)
        (dehors / "cap" / "spec.md").write_text("# SECRET\n", encoding="utf-8")
        (dehors / "design.md").write_text("# SECRET\n", encoding="utf-8")
        self.ecrire({f"{CH}/proposal.md": "# Prop\n"})
        os.symlink(dehors / "design.md", self.racine / CH / "design.md")
        (self.racine / CH / "specs").mkdir()
        os.symlink(dehors / "cap", self.racine / CH / "specs" / "cap")
        (self.racine / "openspec" / "specs").mkdir(parents=True)
        os.symlink(dehors / "cap", self.racine / "openspec" / "specs" / "cap")
        textes = [f["texte"] for f in lire_markdown_openspec(self.racine)]
        self.assertEqual(textes, ["# Prop\n"])

    def test_fifo_ignoree(self):
        self.ecrire({f"{CH}/proposal.md": "# Prop\n"})
        os.mkfifo(self.racine / CH / "design.md")
        self.assertEqual(self.chemins(), [f"{CH}/proposal.md"])


class TestPlafonds(Base):
    def test_fichier_de_plus_d_un_mo_tronque(self):
        gros = ("x" * 1023 + "\n") * 1100  # 1,07 Mo
        self.ecrire({f"{CH}/proposal.md": "# Prop\n", f"{CH}/plan.md": gros})
        prop, plan = lire_markdown_openspec(self.racine)
        self.assertFalse(prop["tronque"])
        self.assertTrue(plan["tronque"])
        self.assertEqual(plan["taille"], len(gros))
        self.assertEqual(len(plan["texte"].encode()), 1024 * 1024)

    def test_plafond_global(self):
        with mock.patch.object(module_specs, "MD_PAR_FICHIER", 100), \
                mock.patch.object(module_specs, "MD_PLAFOND", 250):
            self.ecrire({f"{CH}/proposal.md": "a" * 90, f"{CH}/design.md": "b" * 150,
                         f"{CH}/tasks.md": "c" * 80, f"{CH}/plan.md": "d" * 10})
            prop, design, tasks, plan = lire_markdown_openspec(self.racine)
        self.assertEqual((prop["texte"], prop["tronque"]), ("a" * 90, False))
        self.assertEqual((design["texte"], design["tronque"]), ("b" * 100, True))
        self.assertEqual((tasks["texte"], tasks["tronque"]), ("c" * 60, True))
        self.assertEqual((plan["texte"], plan["tronque"], plan["taille"]), ("", True, 10))
        nb = sum(len(f["texte"].encode()) for f in (prop, design, tasks, plan))
        self.assertLessEqual(nb, 250)

    def test_plafonds_par_defaut(self):
        self.assertEqual(module_specs.MD_PAR_FICHIER, 1024 * 1024)
        self.assertEqual(module_specs.MD_PLAFOND, 5 * 1024 * 1024)


class TestLigneDuChange(Base):
    def spec(self):
        [s] = lire_specs(self.racine, [], [])
        return s

    def test_date_de_creation_du_change(self):
        self.ecrire({f"{CH}/proposal.md": "# Prop\n", f"{CH}/.openspec.yaml": "schema: spec-driven\ncreated: 2026-10-08\n",
                     f"{CH}/tasks.md": "- [ ] a\n"})
        s = self.spec()
        self.assertEqual((s.date, s.etat), ("2026-10-08", "plan"))

    def test_date_citee(self):
        self.ecrire({f"{CH}/proposal.md": "# Prop\n", f"{CH}/.openspec.yaml": "created: '2026-10-07'\n"})
        self.assertEqual(self.spec().date, "2026-10-07")

    def test_sans_openspec_yaml_pas_de_date(self):
        self.ecrire({f"{CH}/proposal.md": "# Prop\n", f"{CH}/.openspec.yaml": "created: bientôt\n"})
        self.assertEqual(self.spec().date, "")

    def test_archive_garde_la_date_du_dossier(self):
        arch = "openspec/changes/archive/2026-09-30-vieux"
        self.ecrire({f"{arch}/proposal.md": "# V\n", f"{arch}/.openspec.yaml": "created: 2026-09-01\n"})
        s = self.spec()
        self.assertEqual((s.date, s.etat), ("2026-09-30", "archivée"))

    def test_lien_design(self):
        self.ecrire({f"{CH}/proposal.md": "# Prop\n", f"{CH}/design.md": "# D\n"})
        self.assertEqual(self.spec().design, f"{CH}/design.md")

    def test_sans_design(self):
        self.ecrire({f"{CH}/proposal.md": "# Prop\n"})
        self.assertIsNone(self.spec().design)


if __name__ == "__main__":
    unittest.main()
