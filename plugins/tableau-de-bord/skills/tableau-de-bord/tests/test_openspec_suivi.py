"""Suivi d'un projet OpenSpec : groupes de tâches, questions ouvertes, capacités, validité."""
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tests.aide import repo_demo  # noqa: F401  (met aussi scripts/ dans sys.path)
from tdb.specs import lire_specs, valider_openspec

CH = "openspec/changes/ajout-truc"
TASKS = """# Tasks

Intro avec - [ ] qui ne compte pas ailleurs

## 1. QW2: visual proof of concept

- [x] 1.1 a
- [x] 1.2 b
  - [ ] 1.2a sous-tâche
- [ ] 1.3 c

## 2. Sans tâche

Du texte seulement.

## 3. Fini

- [X] 3.1 z
"""
DESIGN = """# Design

## Decisions

- pas une question

## Open Questions

- ~~Réglée~~ Décidée hier.
- Le nom de `toolName` reste à voir. Deuxième phrase ignorée.
  suite sur une autre ligne
- **Gras** et __souligné__ avec [lien](http://x.y) et `code`: ok
  - sous-point qui n'est pas un point à part
- """ + "long " * 80 + """

## Risks

- hors section
"""
SPEC_CAP = """# Cap

### Requirement: Un
#### Scenario: a
#### Scenario: b
### Requirement: Deux
#### Scenario: c
"""


class Base(unittest.TestCase):
    def lire(self, fichiers, valider=None):
        with tempfile.TemporaryDirectory() as t:
            racine = Path(t)
            for chemin, contenu in fichiers.items():
                (racine / chemin).parent.mkdir(parents=True, exist_ok=True)
                (racine / chemin).write_text(contenu, encoding="utf-8")
            return lire_specs(racine, [], [], valider=valider)


class TestGroupes(Base):
    def test_groupes_par_titre_de_niveau_deux(self):
        [s] = self.lire({f"{CH}/proposal.md": "# T\n", f"{CH}/tasks.md": TASKS})
        self.assertEqual(s.groupes, [
            {"titre": "1. QW2: visual proof of concept", "faites": 2, "code": 0, "nb": 4, "maturite": None},
            {"titre": "3. Fini", "faites": 1, "code": 0, "nb": 1, "maturite": None}])
        self.assertEqual((s.faites, s.nb), (3, 5))

    def test_sans_tasks_aucun_groupe(self):
        [s] = self.lire({f"{CH}/proposal.md": "# T\n"})
        self.assertEqual(s.groupes, [])

    def test_cases_avant_le_premier_titre_ignorees_des_groupes(self):
        [s] = self.lire({f"{CH}/proposal.md": "# T\n", f"{CH}/tasks.md": "- [ ] seule\n"})
        self.assertEqual(s.groupes, [])


TASKS_CODE = """# Tasks

## 1. Lot un
<!-- maturite: specifie, planifie, relu 2026-10-10 -->

- [x] 1.1 vérifiée
- [ ] 1.2 code fait <!-- code: fait -->
- [x] 1.3 déjà vérifiée <!-- code: fait -->
- [ ] 1.4 à faire

## 2. Lot deux
<!-- maturité : Spécifié -->

- [ ] 2.1 a
"""


class TestCodeFaitEtMaturite(Base):
    def lire_code(self):
        return self.lire({f"{CH}/proposal.md": "# T\n", f"{CH}/tasks.md": TASKS_CODE})

    def test_code_fait_compte_a_part(self):
        [s] = self.lire_code()
        g1, g2 = s.groupes
        self.assertEqual((g1["faites"], g1["code"], g1["nb"]), (2, 1, 4))
        self.assertEqual((g2["faites"], g2["code"], g2["nb"]), (0, 0, 1))
        self.assertEqual((s.faites, s.code, s.nb), (2, 1, 5))

    def test_code_fait_ne_change_pas_l_etat(self):
        [s] = self.lire({f"{CH}/proposal.md": "# T\n",
                         f"{CH}/tasks.md": "## A\n\n- [ ] a <!-- code: fait -->\n"})
        self.assertEqual(s.etat, "plan")

    def test_maturite_complete(self):
        [s] = self.lire_code()
        self.assertEqual(s.groupes[0]["maturite"],
                         {"specifie": True, "planifie": True, "relu": True, "date": "2026-10-10"})

    def test_maturite_partielle_accents_facultatifs(self):
        [s] = self.lire_code()
        self.assertEqual(s.groupes[1]["maturite"],
                         {"specifie": True, "planifie": False, "relu": False, "date": ""})

    def test_maturite_absente_ou_vide(self):
        [s] = self.lire({f"{CH}/proposal.md": "# T\n",
                         f"{CH}/tasks.md": "## A\n<!-- maturite: bof -->\n\n- [ ] a\n"})
        self.assertIsNone(s.groupes[0]["maturite"])

    def test_commentaire_loin_du_titre_ignore(self):
        [s] = self.lire({f"{CH}/proposal.md": "# T\n",
                         f"{CH}/tasks.md": "## A\n\n- [ ] a\n<!-- maturite: relu -->\n"})
        self.assertIsNone(s.groupes[0]["maturite"])


class TestQuestions(Base):
    def questions(self, design):
        [s] = self.lire({f"{CH}/proposal.md": "# T\n", f"{CH}/design.md": design})
        return s.questions

    def test_questions_ouvertes_seulement(self):
        q = self.questions(DESIGN)
        self.assertEqual(len(q), 3)
        self.assertEqual(q[0], "Le nom de toolName reste à voir.")
        self.assertEqual(q[1], "Gras et souligné avec lien et code: ok")
        self.assertEqual(len(q[2]), 200)
        self.assertTrue(q[2].endswith("…"))

    def test_underscores_de_code_conserves(self):
        q = self.questions("## Open Questions\n\n- Nom `<cible>___<outil>` et `a_b` supposé.\n")
        self.assertEqual(q, ["Nom <cible>___<outil> et a_b supposé."])

    def test_titre_francais_accepte(self):
        self.assertEqual(self.questions("## Questions ouvertes\n\n- Qui paie ?\n"), ["Qui paie ?"])

    def test_sans_design_ou_sans_section(self):
        self.assertEqual(self.questions("## Decisions\n\n- x\n"), [])
        [s] = self.lire({f"{CH}/proposal.md": "# T\n"})
        self.assertEqual(s.questions, [])

    def test_changes_archives_sans_questions(self):
        arch = "openspec/changes/archive/2026-09-30-vieux"
        [s] = self.lire({f"{arch}/proposal.md": "# V\n", f"{arch}/design.md": DESIGN})
        self.assertEqual(s.questions, [])


class TestCapacites(Base):
    def test_requirements_et_scenarios(self):
        [s] = self.lire({f"{CH}/proposal.md": "# T\n",
                         f"{CH}/specs/beta/spec.md": SPEC_CAP,
                         f"{CH}/specs/alpha/spec.md": "### Requirement: Seul\n"})
        self.assertEqual(s.capacites, [{"nom": "alpha", "requirements": 1, "scenarios": 0},
                                       {"nom": "beta", "requirements": 2, "scenarios": 3}])

    def test_lien_vers_l_exterieur_ignore(self):
        with tempfile.TemporaryDirectory() as t:
            racine, dehors = Path(t) / "repo", Path(t) / "dehors"
            dehors.mkdir()
            (dehors / "spec.md").write_text(SPEC_CAP, encoding="utf-8")
            cap = racine / CH / "specs" / "fuite"
            cap.mkdir(parents=True)
            (racine / CH / "proposal.md").write_text("# T\n", encoding="utf-8")
            (cap / "spec.md").symlink_to(dehors / "spec.md")
            [s] = lire_specs(racine, [])
        self.assertEqual(s.capacites, [])


def resultat(code, sortie="", erreur=""):
    return subprocess.CompletedProcess(["openspec"], code, sortie, erreur)


class TestValidite(unittest.TestCase):
    def test_non_verifie_sans_cli(self):
        with mock.patch("tdb.specs.shutil.which", return_value=None):
            self.assertEqual(valider_openspec(Path("/tmp"), "x"), {"etat": "non vérifié", "erreur": ""})

    def test_ok(self):
        with mock.patch("tdb.specs.shutil.which", return_value="/bin/openspec"), \
             mock.patch("tdb.specs.subprocess.run", return_value=resultat(0, "valid")) as run:
            self.assertEqual(valider_openspec(Path("/tmp"), "x")["etat"], "ok")
        args, kw = run.call_args
        self.assertEqual(args[0], ["/bin/openspec", "validate", "x", "--strict"])
        self.assertEqual((kw["stdin"], kw["timeout"], kw["cwd"]), (subprocess.DEVNULL, 20, Path("/tmp")))

    def test_ko_premiere_ligne_d_erreur(self):
        with mock.patch("tdb.specs.shutil.which", return_value="/bin/openspec"), \
             mock.patch("tdb.specs.subprocess.run", return_value=resultat(1, "\n✗ Erreur A\nB\n", "")):
            self.assertEqual(valider_openspec(Path("/tmp"), "x"), {"etat": "ko", "erreur": "✗ Erreur A"})

    def test_delai_ou_erreur_systeme_jamais_fatal(self):
        for exc in (subprocess.TimeoutExpired("openspec", 20), OSError("boum")):
            with mock.patch("tdb.specs.shutil.which", return_value="/bin/openspec"), \
                 mock.patch("tdb.specs.subprocess.run", side_effect=exc):
                self.assertEqual(valider_openspec(Path("/tmp"), "x")["etat"], "non vérifié")

    def test_branchee_dans_lire_specs_pour_les_changes_actifs_seulement(self):
        appels = []
        valider = lambda racine, nom: appels.append(nom) or {"etat": "ok", "erreur": ""}
        arch = "openspec/changes/archive/2026-09-30-vieux"
        specs = Base.lire(Base(), {f"{CH}/proposal.md": "# A\n", f"{arch}/proposal.md": "# V\n"}, valider)
        self.assertEqual(appels, ["ajout-truc"])
        self.assertEqual({s.titre: s.validite for s in specs},
                         {"A": {"etat": "ok", "erreur": ""}, "V": None})

    def test_defaut_sans_validation(self):
        [s] = Base.lire(Base(), {f"{CH}/proposal.md": "# A\n"})
        self.assertIsNone(s.validite)


if __name__ == "__main__":
    unittest.main()
