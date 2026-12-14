"""Lot de documents de l'Artifact live : page, écritures ArtifactData, point d'entrée."""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from tests.aide import SCRIPTS, repo_demo
from tdb.live import lot_live, page_live


def live(**extra) -> dict:
    base = {
        "titre": "Trésorerie",
        "url": None,
        "sources": [
            {"id": "solde", "titre": "Solde du compte", "description": "Le solde",
             "connecteur": "Compta", "outil": "get_context", "args": {"company_id": 4242}},
            {"id": "factures_retard", "titre": "Factures en retard", "description": "",
             "connecteur": "Compta", "outil": "list_customer_invoices", "args": {}},
        ],
        "indicateurs": [
            {"titre": "Solde", "source": "solde", "champ": "balance", "format": "euros"},
            {"titre": "Factures en retard", "source": "factures_retard", "champ": None, "format": "nombre"},
        ],
    }
    base.update(extra)
    return base


def sans_script(page: str) -> str:
    return re.sub(r"<(script|style)\b.*?</\1>", "", page, flags=re.S)


class TestPage(unittest.TestCase):
    def test_aucun_chiffre_en_dur(self):
        page = page_live(live())
        visible = re.sub(r"<[^>]*>", "", sans_script(page))
        self.assertNotRegex(visible, r"\d")
        self.assertEqual(page.count('<div class="live-valeur">-</div>'), 2)
        self.assertNotIn(chr(0x2014), page)
        self.assertNotIn(chr(0x2013), page)

    def test_marques(self):
        page = page_live(live())
        self.assertRegex(page, r'data-source="solde"[^>]*data-field="balance"[^>]*data-row="0"')
        cartes = re.findall(r'<div class="live-carte"[^>]*>', page)
        self.assertEqual(len(cartes), 2)
        self.assertIn('data-source="factures_retard"', cartes[1])
        self.assertNotIn("data-field", cartes[1])

    def test_un_seul_script_ondata(self):
        page = page_live(live())
        self.assertEqual(len(re.findall(r"<script\b", page)), 1)
        self.assertEqual(len(re.findall(r"</script>", page)), 1)
        self.assertIn("dash.onData(", page)
        self.assertNotIn("dash.loader(", page)
        self.assertNotIn("dash.calc(", page)
        self.assertNotIn("innerHTML", page)

    def test_titre_echappe(self):
        titre = '<script>alert(1)</script> "x"'
        page = page_live(live(titre=titre))
        self.assertIn("&lt;script&gt;", page)
        self.assertIn("&quot;", page)
        self.assertNotIn("<script>alert", page)
        self.assertEqual(len(re.findall(r"<script\b", page)), 1)

    def test_titre_indicateur_echappe(self):
        l = live()
        l["indicateurs"][0]["titre"] = "<b>x</b>"
        self.assertNotIn("<b>x", page_live(l))


class TestLiveLignes(unittest.TestCase):
    def lignes(self, valeur):
        if not shutil.which("node"):
            raise unittest.SkipTest("node absent")
        page = page_live(live())
        m = re.search(r"function liveLignes.*?// fin liveLignes", page, flags=re.S)
        self.assertIsNotNone(m)
        res = subprocess.run(["node", "-e", m.group(0) + f"\nprocess.stdout.write(JSON.stringify(liveLignes({json.dumps(valeur)})));"],
                             capture_output=True, text=True)
        if res.returncode:
            raise AssertionError(res.stderr)
        return json.loads(res.stdout)

    def test_objet_aplati(self):
        self.assertEqual(self.lignes({"bank": {"balance": 3}, "nom": "x"}),
                         [{"bank.balance": 3, "nom": "x"}])

    def test_rows_data_results(self):
        self.assertEqual(self.lignes({"rows": [{"a": 1}]}), [{"a": 1}])
        self.assertEqual(self.lignes({"data": [{"a": 2}]}), [{"a": 2}])
        self.assertEqual(self.lignes({"results": [{"a": 3}]}), [{"a": 3}])

    def test_tableau_tel_quel(self):
        self.assertEqual(self.lignes([{"a": 1}, {"a": 2}]), [{"a": 1}, {"a": 2}])

    def test_scalaire_et_vide(self):
        self.assertEqual(self.lignes(5), [{"valeur": 5}])
        self.assertEqual(self.lignes(None), [])


class TestLot(unittest.TestCase):
    def test_ordre_et_formes(self):
        lot = lot_live(live(), "2026-10-11 10:00")
        self.assertEqual(lot[0], {"op": "set", "collection": "dash", "doc_id": "meta",
                                  "data": {"title": "Trésorerie"}})
        self.assertEqual([d["doc_id"] for d in lot], ["meta", "solde", "factures_retard", "index.html"])
        self.assertEqual(lot[1], {"op": "set", "collection": "datasets", "doc_id": "solde", "data": {
            "title": "Solde du compte", "description": "Le solde",
            "source": {"kind": "query", "connector": "Compta", "tool": "get_context",
                       "args": {"company_id": 4242}}}})
        self.assertEqual(lot[-1]["collection"], "files")
        self.assertEqual(lot[-1]["data"], {"text": page_live(live())})
        for d in lot:
            self.assertLess(len(json.dumps(d["data"], ensure_ascii=False).encode()), 256 * 1024)

    def test_if_version_seulement_sur_les_documents_connus(self):
        lot = lot_live(live(), "2026-10-11 10:00",
                       {"dash/meta": 3, "datasets/solde": 2, "files/index.html": 5})
        par_id = {d["doc_id"]: d for d in lot}
        self.assertEqual(par_id["meta"]["if_version"], 3)
        self.assertEqual(par_id["solde"]["if_version"], 2)
        self.assertEqual(par_id["index.html"]["if_version"], 5)
        self.assertNotIn("if_version", par_id["factures_retard"])

    def test_sans_versions_aucun_if_version(self):
        self.assertFalse([d for d in lot_live(live(), "x") if "if_version" in d])

    def test_dataset_retire_du_yaml_supprime(self):
        lot = lot_live(live(), "x", {"datasets/solde": 2, "datasets/vieux": 4, "dash/meta": 1})
        self.assertIn({"op": "delete", "collection": "datasets", "doc_id": "vieux", "if_version": 4}, lot)
        self.assertEqual([d["doc_id"] for d in lot if d["op"] == "delete"], ["vieux"])

    def test_plus_de_50_entrees_refuse(self):
        gros = live(sources=[{"id": f"s{i}", "titre": "S", "description": "", "connecteur": "C",
                              "outil": "lire", "args": {}} for i in range(49)])
        with self.assertRaises(ValueError) as e:
            lot_live(gros, "x")  # 1 meta + 49 datasets + 1 page = 51
        self.assertIn("50", str(e.exception))


class TestCli(unittest.TestCase):
    def lancer(self, repo, *options):
        return subprocess.run([sys.executable, str(SCRIPTS / "live.py"), "lot", *options, str(repo)],
                              capture_output=True, text=True)

    YAML = ("live:\n  titre: T\n  sources:\n    - id: s\n      titre: S\n      connecteur: Compta\n"
            "      outil: get_context\n      args: {}\n  indicateurs:\n    - {titre: I, source: s, format: texte}\n")

    def test_cli_versions(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = repo_demo(Path(tmp) / "p", [("init", {"a.txt": "a", ".claude/tableau-de-bord.yaml": self.YAML})])
            f = Path(tmp) / "v.json"
            f.write_text('{"dash/meta": 7, "datasets/vieux": 2}', encoding="utf-8")
            res = self.lancer(repo, "--versions", str(f))
            self.assertEqual(res.returncode, 0, res.stderr)
            lot = json.loads(res.stdout)
            self.assertEqual(lot[0]["if_version"], 7)
            self.assertEqual(lot[-1], {"op": "delete", "collection": "datasets", "doc_id": "vieux", "if_version": 2})

    def test_cli_versions_invalides(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = repo_demo(Path(tmp) / "p", [("init", {"a.txt": "a", ".claude/tableau-de-bord.yaml": self.YAML})])
            f = Path(tmp) / "v.json"
            for contenu in ("pas du json", "[1]", '{"dash/meta": "3"}', '{"dash/meta": true}'):
                with self.subTest(contenu=contenu):
                    f.write_text(contenu, encoding="utf-8")
                    res = self.lancer(repo, "--versions", str(f))
                    self.assertEqual(res.returncode, 1)
                    self.assertIn("versions", res.stderr)
            res = self.lancer(repo, "--versions", str(Path(tmp) / "absent.json"))
            self.assertEqual(res.returncode, 1)
            self.assertIn("versions", res.stderr)

    def test_cli_plus_de_50_entrees(self):
        with tempfile.TemporaryDirectory() as tmp:
            srcs = "".join(f"    - {{id: s{i}, titre: S, connecteur: C, outil: get_x}}\n" for i in range(49))
            y = f"live:\n  titre: T\n  sources:\n{srcs}  indicateurs:\n    - {{titre: I, source: s0, format: texte}}\n"
            repo = repo_demo(Path(tmp) / "p", [("init", {"a.txt": "a", ".claude/tableau-de-bord.yaml": y})])
            res = self.lancer(repo)
            self.assertEqual(res.returncode, 1)
            self.assertIn("50", res.stderr)

    def test_cli_sans_live(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = repo_demo(Path(tmp) / "p", [("init", {"a.txt": "a"})])
            res = self.lancer(repo)
            self.assertEqual(res.returncode, 1)
            self.assertIn("live", res.stderr)

    def test_cli_avec_live(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = repo_demo(Path(tmp) / "p", [("init", {"a.txt": "a", ".claude/tableau-de-bord.yaml":
                "live:\n  titre: T\n  sources:\n    - id: s\n      titre: S\n      connecteur: Compta\n"
                "      outil: get_context\n      args: {}\n  indicateurs:\n    - {titre: I, source: s, format: texte}\n"})])
            res = self.lancer(repo)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertEqual(json.loads(res.stdout)[0]["data"], {"title": "T"})


if __name__ == "__main__":
    unittest.main()
