"""Clé `listes` : une section de la vue interne lue dans un fichier JSON produit par le projet.

Exemple : les tickets restant à traiter, exportés par un outil du projet.
Le skill ne lance aucune commande : il lit un fichier du repo.
"""
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from tests.aide import repo_demo
from tests.test_sections import SANS_ENV, Base, donnees, rendu, sections, sommaire
from tdb.config import ErreurConfig, charger_config

YAML = ("listes:\n- id: atraiter\n  titre: Tickets à traiter\n  fichier: .claude/tableau-de-bord/a-traiter.json\n")
FICHIER = ".claude/tableau-de-bord/a-traiter.json"
LISTE = {"genere": "2026-10-12 11:00", "elements": [
    {"titre": "TICKET-4207 retirer le smoke Codespaces", "lien": "https://tickets.example.com/browse/TICKET-4207",
     "etat": "To Do", "meta": "personne ne s'en occupe", "groupe": "Support & Issues GitHub"},
    {"titre": "TICKET-4260 upgrade uv.lock", "lien": "javascript:alert(1)", "etat": "READY",
     "groupe": "PRs GitHub"},
]}


class TestListes(Base):
    def test_section_rendue_avec_elements_et_date(self):
        html = self.generer({".claude/tableau-de-bord.yaml": YAML, FICHIER: json.dumps(LISTE)})
        d = donnees(html)
        [l] = d["listes"]
        self.assertEqual((l["id"], l["titre"], l["genere"]), ("atraiter", "Tickets à traiter", "2026-10-12 11:00"))
        self.assertEqual(len(l["elements"]), 2)
        page = rendu(html)
        self.assertIn("atraiter", sections(page))
        self.assertIn("atraiter", sommaire(page))
        self.assertIn("TICKET-4207 retirer le smoke Codespaces", page)
        self.assertIn('href="https://tickets.example.com/browse/TICKET-4207"', page)
        self.assertIn("Support &amp; Issues GitHub", page)

    def test_lien_non_http_retire(self):
        d = donnees(self.generer({".claude/tableau-de-bord.yaml": YAML, FICHIER: json.dumps(LISTE)}))
        self.assertIsNone(d["listes"][0]["elements"][1]["lien"])

    def test_echappement(self):
        piege = {"elements": [{"titre": "<img src=x onerror=alert(1)>"}]}
        page = rendu(self.generer({".claude/tableau-de-bord.yaml": YAML, FICHIER: json.dumps(piege)}))
        self.assertNotIn("<img src=x", page)

    def test_liste_vide_section_absente(self):
        page = rendu(self.generer({".claude/tableau-de-bord.yaml": YAML, FICHIER: json.dumps({"elements": []})}))
        self.assertNotIn("atraiter", sections(page))

    def test_fichier_absent_ou_illisible_avertit(self):
        d = donnees(self.generer({".claude/tableau-de-bord.yaml": YAML}))
        self.assertEqual(d["listes"][0]["elements"], [])
        self.assertTrue([a for a in d["reperes"]["avertissements"] if "Tickets à traiter" in a])

    def test_json_invalide_avertit(self):
        d = donnees(self.generer({".claude/tableau-de-bord.yaml": YAML, FICHIER: "{pas du json"}))
        self.assertTrue([a for a in d["reperes"]["avertissements"] if "Tickets à traiter" in a])

    def test_liste_utilisable_dans_sections(self):
        yaml_texte = YAML + "sections: [atraiter, points]\n"
        page = rendu(self.generer({".claude/tableau-de-bord.yaml": yaml_texte, FICHIER: json.dumps(LISTE)}))
        self.assertEqual(sections(page), ["atraiter"])

    def test_jamais_dans_la_vue_client(self):
        yaml_texte = "vue_client: true\n" + YAML
        self.generer({".claude/tableau-de-bord.yaml": yaml_texte, FICHIER: json.dumps(LISTE)})
        client = (Path(self.tmp.name) / "p/.claude/tableau-de-bord/client.html").read_text(encoding="utf-8")
        self.assertNotIn("TICKET-4207", client)


class TestConfigListes(unittest.TestCase):
    def charger(self, yaml_texte: str):
        with tempfile.TemporaryDirectory() as t:
            (Path(t) / ".claude").mkdir()
            (Path(t) / ".claude" / "tableau-de-bord.yaml").write_text(yaml_texte, encoding="utf-8")
            with mock.patch.dict(os.environ, SANS_ENV):
                return charger_config(Path(t))

    def refus(self, yaml_texte: str):
        with self.assertRaises(ErreurConfig) as e:
            self.charger(yaml_texte)
        self.assertEqual(e.exception.champ, "listes")

    def test_champs_obligatoires(self):
        self.refus("listes:\n- titre: X\n  fichier: a.json\n")
        self.refus("listes:\n- id: x\n  fichier: a.json\n")
        self.refus("listes:\n- id: x\n  titre: X\n")

    def test_id_simple_et_unique(self):
        self.refus("listes:\n- {id: 'a b', titre: X, fichier: a.json}\n")
        self.refus("listes:\n- {id: fait, titre: X, fichier: a.json}\n")  # nom d'une section existante
        self.refus("listes:\n- {id: x, titre: X, fichier: a.json}\n- {id: x, titre: Y, fichier: b.json}\n")

    def test_fichier_dans_le_repo(self):
        self.refus("listes:\n- {id: x, titre: X, fichier: /etc/passwd}\n")
        self.refus("listes:\n- {id: x, titre: X, fichier: ../a.json}\n")

    def test_valeurs_gardees(self):
        c = self.charger(YAML)
        self.assertEqual(c.listes, [{"id": "atraiter", "titre": "Tickets à traiter", "fichier": FICHIER}])


if __name__ == "__main__":
    unittest.main()
