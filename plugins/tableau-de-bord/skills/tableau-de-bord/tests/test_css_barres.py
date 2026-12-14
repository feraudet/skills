"""Les règles de la ligne d'une spec ne doivent pas toucher les barres des groupes OpenSpec.

Constaté le 2026-10-10 sur téléphone : la règle mobile `.spec .bar` / `.spec .n` atteignait aussi
les barres de groupe imbriquées, et la barre passait sur le compteur « 0/7 ».
"""
import re
import unittest
from pathlib import Path

CSS = (Path(__file__).resolve().parent.parent / "modeles" / "commun.css").read_text(encoding="utf-8")


def regles_mobiles():
    m = re.search(r"@media \(max-width: 520px\) \{(.*?)\}\s*\}", CSS, re.S)
    return m.group(1) if m else ""


class BarresDeGroupe(unittest.TestCase):
    def test_regle_mobile_vise_les_enfants_directs(self):
        mobile = regles_mobiles()
        self.assertIn(".spec > .n", mobile)
        self.assertIn(".spec > .bar", mobile)
        self.assertNotRegex(mobile, r"\.spec \.(n|bar)\b")

    def test_regles_de_base_visent_les_enfants_directs(self):
        self.assertNotRegex(CSS, r"\.spec \.(n|bar)\b")

    def test_groupe_empile_titre_et_deux_lignes(self):
        self.assertRegex(CSS, r"\.suivi \.grp \{[^}]*display: grid")
        self.assertRegex(CSS, r"\.lg \{[^}]*display: grid")

class CodeFaitEtMaturite(unittest.TestCase):
    def test_segment_code_fait_en_bleu(self):
        self.assertRegex(CSS, r"\.bar > span\.code \{[^}]*--accent-2")


class LignesSansColonneEcrasee(unittest.TestCase):
    """Constaté le 2026-10-10 à 430 px : la source des points ouverts (chemin en nowrap) prenait toute
    la largeur et le texte tombait à un caractère par ligne."""

    def test_meta_plafonnee_sur_grand_ecran(self):
        self.assertRegex(CSS, r"ul\.lignes \.meta \{[^}]*max-width: 40vw[^}]*overflow: hidden[^}]*text-overflow: ellipsis")

    def test_une_colonne_sur_mobile(self):
        self.assertRegex(CSS, r"@media \(max-width: 520px\)[^@]*ul\.lignes li \{[^}]*grid-template-columns: minmax\(0, 1fr\)")
        self.assertRegex(CSS, r"@media \(max-width: 520px\)[^@]*ul\.lignes \.meta \{[^}]*white-space: normal[^}]*overflow-wrap: anywhere")


class VueClientSansSuivi(unittest.TestCase):
    def test_vue_client_ne_porte_ni_code_ni_maturite(self):
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
        from tdb.vues import CHAMPS_CLIENT
        for champ in ("code", "maturite", "groupes"):
            self.assertNotIn(champ, CHAMPS_CLIENT["specs"][0])


if __name__ == "__main__":
    unittest.main()
