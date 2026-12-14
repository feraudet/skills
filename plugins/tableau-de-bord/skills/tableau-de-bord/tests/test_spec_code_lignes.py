"""Deux lignes étiquetées par groupe et par change : « Spec » (maturité) et « Code » (barre).

But : distinguer la progression de l'écriture des specs et l'avancement du codage.
Un change archivé n'est pas du code livré.
"""
import re
import tempfile
import unittest
from pathlib import Path

from tests.aide import repo_demo  # noqa: F401  (met aussi scripts/ dans sys.path)
from tdb.specs import lire_specs
from tdb.vues import vue_client, vue_interne
from tests.test_vues import COMMITS, CONFIG, DOCUMENTS, FIL, PRS

MODELES = Path(__file__).resolve().parent.parent / "modeles"
CSS = (MODELES / "commun.css").read_text(encoding="utf-8")
INTERNE = (MODELES / "interne.html").read_text(encoding="utf-8")
COMMUN_JS = (MODELES / "commun.js").read_text(encoding="utf-8")

CH = "openspec/changes/ajout-truc"
ARCH = "openspec/changes/archive/2026-09-30-vieux"
TASKS = """# Tasks

## 1. Premier

<!-- maturite: specifie, planifie, relu 2026-10-10 -->

- [x] 1.1 a
- [ ] 1.2 b <!-- code: fait -->

## 2. Second

<!-- maturite: specifie, planifie -->

- [ ] 2.1 c
"""


def lire(fichiers):
    with tempfile.TemporaryDirectory() as t:
        racine = Path(t)
        for chemin, contenu in fichiers.items():
            (racine / chemin).parent.mkdir(parents=True, exist_ok=True)
            (racine / chemin).write_text(contenu, encoding="utf-8")
        return lire_specs(racine, [], [])


class ChangeArchive(unittest.TestCase):
    def setUp(self):
        self.arch = lire({f"{ARCH}/proposal.md": "# Vieux\n", f"{ARCH}/tasks.md": "- [ ] a\n- [x] b\n"})[0]

    def test_etat_archivee_jamais_livree(self):
        self.assertEqual(self.arch.etat, "archivée")

    def test_decompte_reel_des_cases(self):
        self.assertEqual((self.arch.faites, self.arch.nb, self.arch.code), (1, 2, 0))

    def test_nom_du_change_sans_la_date(self):
        self.assertEqual(self.arch.nom, "vieux")
        self.assertEqual(self.arch.date, "2026-09-30")

    def test_nom_d_un_change_actif(self):
        [s] = lire({f"{CH}/proposal.md": "# T\n"})
        self.assertEqual((s.nom, s.etat), ("ajout-truc", "spec"))

    def test_hors_kpi_livrees_et_hors_taches_en_cours(self):
        vue = vue_interne(CONFIG, COMMITS, [self.arch], FIL, DOCUMENTS, PRS, [], branche="m", worktrees=[])
        self.assertEqual(vue["en_bref"]["livrees"], 0)
        self.assertEqual(vue["en_bref"]["nb_specs"], 0)
        self.assertEqual(vue["en_bref"]["archivees"], 1)
        self.assertEqual(vue["en_cours"]["taches"], [])

    def test_absent_de_la_vue_client(self):
        vue = vue_client(CONFIG, [self.arch], [], [])
        self.assertEqual(vue["specs"], [])
        self.assertEqual(vue["prochaines"], [])

    def test_change_actif_tout_verifie_reste_livre(self):
        [s] = lire({f"{CH}/proposal.md": "# T\n", f"{CH}/tasks.md": "- [x] a\n"})
        self.assertEqual(s.etat, "livrée")


class MaturiteDuChange(unittest.TestCase):
    def maturite(self, tasks):
        [s] = lire({f"{CH}/proposal.md": "# T\n", f"{CH}/tasks.md": tasks})
        return s.maturite

    def test_etape_acquise_si_tous_les_groupes_l_ont(self):
        m = self.maturite(TASKS)
        self.assertEqual((m["specifie"], m["planifie"], m["relu"]), (True, True, False))

    def test_relu_quand_tous_relus_avec_la_date_la_plus_recente(self):
        m = self.maturite("## 1. A\n<!-- maturite: relu 2026-10-08 -->\n- [ ] a\n\n"
                          "## 2. B\n<!-- maturite: relu 2026-10-10 -->\n- [ ] b\n")
        self.assertEqual((m["relu"], m["date"]), (True, "2026-10-10"))

    def test_aucune_maturite_declaree(self):
        self.assertIsNone(self.maturite("## 1. A\n- [ ] a\n"))

    def test_groupe_sans_maturite_empeche_l_etape(self):
        m = self.maturite("## 1. A\n<!-- maturite: specifie -->\n- [ ] a\n\n## 2. B\n- [ ] b\n")
        self.assertFalse(m["specifie"])

    def test_pas_dans_la_vue_client(self):
        from tdb.vues import CHAMPS_CLIENT
        for champ in ("maturite", "nom"):
            self.assertNotIn(champ, CHAMPS_CLIENT["specs"][0])


class MarquageDesLignes(unittest.TestCase):
    """Le gabarit de la vue interne porte les deux lignes étiquetées."""

    def test_etiquettes_fixes_spec_et_code(self):
        self.assertIn('<span class="k">Spec</span>', INTERNE)
        self.assertIn('<span class="k">Code</span>', INTERNE)
        self.assertIn('class="lg"', INTERNE)

    def test_trois_cases_a_cocher(self):
        # Mots complets, accordés à « spec » (des abréviations seraient difficiles à comprendre).
        for mot in ("spécifiée", "planifiée", "relue le "):
            self.assertIn(f"'{mot}", INTERNE)
        self.assertRegex(INTERNE, r'class="cb \$\{[^}]*\? \'on\' : \'off\'\}"')

    def test_maturite_non_renseignee_dite_en_clair(self):
        # Sans marqueur, trois cases grises laissaient croire que rien n'était fait.
        self.assertIn("maturité non renseignée", INTERNE)

    def test_texte_du_code(self):
        # « 43 tâches : 39 vérifiées · 2 codées, à vérifier · 2 à faire » : les quatre nombres se lisent.
        self.assertIn("tâches : ", INTERNE)
        self.assertIn("vérifiées", INTERNE)
        self.assertIn("codées, à vérifier", INTERNE)
        self.assertIn("à faire", INTERNE)
        self.assertNotIn("code fait / ", INTERNE)

    def test_archive_sans_ligne_code(self):
        self.assertIn("spec archivée (", INTERNE)
        self.assertIn("s.etat === 'archivée'", INTERNE)

    def test_etat_archivee_connu_des_pastilles(self):
        self.assertRegex(COMMUN_JS, r"'archivée':\s*'mute'")


class MiseEnPage(unittest.TestCase):
    def regle(self, selecteur):
        m = re.search(r"(?m)^" + re.escape(selecteur) + r" \{([^}]*)\}", CSS)
        self.assertIsNotNone(m, selecteur)
        return m.group(1)

    def test_etiquette_a_largeur_fixe_pour_aligner_les_lignes(self):
        self.assertRegex(self.regle(".lg"), r"grid-template-columns: \d+(\.\d+)?(px|ch|em) minmax\(0, 1fr\)")

    def test_contenu_de_ligne_sans_debordement(self):
        v = self.regle(".lg .v")
        self.assertIn("flex-wrap: wrap", v)
        self.assertIn("min-width: 0", v)

    def test_case_non_cochee_grisee(self):
        self.assertRegex(self.regle(".cb.off"), r"opacity: \.\d+")

    def test_barre_de_code_prend_la_place_restante(self):
        self.assertRegex(self.regle(".lg .bar"), r"flex: 1 1 \d+px")


if __name__ == "__main__":
    unittest.main()
