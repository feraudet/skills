import tempfile
import unittest
from pathlib import Path

from tests.aide import repo_demo
from tdb.config import ErreurConfig, charger_config


def yaml_live(source_extra: str = "", indicateur: str = "{titre: Solde, source: solde, format: euros}",
              outil: str = "get_context", args: str = "{company_id: 4242}",
              id_source: str = "solde") -> str:
    return (
        "live:\n"
        "  titre: Trésorerie\n"
        "  sources:\n"
        f"    - id: {id_source}\n"
        "      titre: Solde du compte\n"
        "      connecteur: Compta\n"
        f"      outil: {outil}\n"
        f"      args: {args}\n"
        f"{source_extra}"
        "  indicateurs:\n"
        f"    - {indicateur}\n"
    )


class TestLiveConfig(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = repo_demo(Path(self.tmp.name) / "projet", [("init", {"a.txt": "a"})])

    def ecrire_yaml(self, contenu: str):
        f = self.repo / ".claude" / "tableau-de-bord.yaml"
        f.parent.mkdir(exist_ok=True)
        f.write_text(contenu, encoding="utf-8")

    def refuse(self, contenu: str, *morceaux: str):
        self.ecrire_yaml(contenu)
        with self.assertRaises(ErreurConfig) as e:
            charger_config(self.repo)
        self.assertEqual(e.exception.champ, "live")
        for m in morceaux:
            self.assertIn(m, e.exception.message)

    def test_sans_live_vaut_none(self):
        self.assertIsNone(charger_config(self.repo).live)

    def test_bloc_valide(self):
        self.ecrire_yaml("live:\n  titre: Trésorerie\n  sources:\n    - id: solde\n"
                         "      titre: Solde\n      connecteur: Compta\n      outil: get_context\n"
                         "      args: {company_id: 4242}\n  indicateurs:\n"
                         "    - {titre: Solde, source: solde, champ: balance, format: euros}\n")
        live = charger_config(self.repo).live
        self.assertEqual(live["titre"], "Trésorerie")
        self.assertIsNone(live["url"])
        self.assertEqual(live["sources"][0]["args"], {"company_id": 4242})
        self.assertEqual(live["sources"][0]["description"], "")
        self.assertEqual(live["indicateurs"][0]["format"], "euros")
        self.assertEqual(live["indicateurs"][0]["champ"], "balance")

    def test_args_et_champ_absents(self):
        self.ecrire_yaml("live:\n  titre: T\n  sources:\n    - {id: s, titre: S, connecteur: C, outil: get_x}\n"
                         "  indicateurs:\n    - {titre: I, source: s, format: nombre}\n")
        live = charger_config(self.repo).live
        self.assertEqual(live["sources"][0]["args"], {})
        self.assertIsNone(live["indicateurs"][0]["champ"])

    def test_outil_ecriture_refuse(self):
        for outil in ("create_invoice", "UPDATE_x", "gmail_send", "set_label"):
            with self.subTest(outil=outil):
                self.refuse(yaml_live(outil=outil), "live.sources[solde]")

    def test_liste_blanche_des_outils(self):
        for outil in ("slack_add_reaction", "slack_schedule_message", "mark_message_spam",
                      "untrash_message", "insertText", "appendRows", "moveFile", "copyFile",
                      "renameFile", "setFilePermission", "ssh_execute"):
            with self.subTest(refuse=outil):
                self.refuse(yaml_live(outil=outil), "live.sources[solde]")
        for outil in ("get_context", "list_labels", "get_posts", "list_transactions",
                      "search_threads", "query_trial_balance", "readDocument",
                      "slack_read_channel", "gmail_search_threads", "fetch_x", "describe_x"):
            with self.subTest(accepte=outil):
                self.ecrire_yaml(yaml_live(outil=outil))
                self.assertEqual(charger_config(self.repo).live["sources"][0]["outil"], outil)

    def test_verbe_de_lecture_suivi_d_une_ecriture_refuse(self):
        # Un nom qui commence par un verbe de lecture mais contient une écriture ne passe pas.
        for outil in ("get_and_delete_x", "getAndDelete", "list_then_update", "slack_list_and_send",
                      "read-write_x", "fetch_or_create", "gettings", "listen_x", "readwrite_x",
                      "search_replace", "query_run_x"):
            with self.subTest(refuse=outil):
                self.refuse(yaml_live(outil=outil), "live.sources[solde]")

    def test_secrets_dans_les_textes_de_la_source(self):
        for champ in ("titre", "connecteur", "description"):
            with self.subTest(champ=champ):
                contenu = yaml_live(source_extra="      description: x\n").replace(
                    f"      {champ}: ", f"      {champ}: eyJhbGciOi", 1)
                self.refuse(contenu, "live.sources[solde]", champ)
        self.refuse(yaml_live(outil="AKIAIOSFODNN7"), "live.sources[solde]")

    def test_run_operations_get_seulement(self):
        self.ecrire_yaml(yaml_live(outil="run_operations", args="{operations: [{method: get}]}"))
        self.assertEqual(charger_config(self.repo).live["sources"][0]["outil"], "run_operations")
        self.refuse(yaml_live(outil="run_operations",
                              args="{operations: [{method: GET}, {method: POST}]}"), "live.sources[solde]")
        self.refuse(yaml_live(outil="run_operations", args="{}"), "live.sources[solde]")

    def test_secret_refuse(self):
        for args in ("{api_key: x}", "{headers: {Authorization: y}}", '{q: "Bearer abc"}',
                     '{liste: ["sk-123"]}', "{liste: [{Token: z}]}"):
            with self.subTest(args=args):
                self.refuse(yaml_live(args=args), "live.sources[solde]")

    def test_id_invalide_ou_double(self):
        self.refuse(yaml_live(id_source='"a b"'), "live.sources")
        # Les deux sources sont déclarées avant les indicateurs : double id refusé.
        self.refuse("live:\n  titre: T\n  sources:\n"
                    "    - {id: solde, titre: A, connecteur: C, outil: get_x}\n"
                    "    - {id: solde, titre: B, connecteur: C, outil: get_x}\n"
                    "  indicateurs:\n    - {titre: I, source: solde, format: texte}\n", "live.sources[solde]")

    def test_indicateur_source_inconnue(self):
        self.refuse(yaml_live(indicateur="{titre: Solde, source: absente, format: euros}"),
                    "live.indicateurs[0]")

    def test_format_inconnu(self):
        self.refuse(yaml_live(indicateur="{titre: Solde, source: solde, format: monnaie}"),
                    "live.indicateurs[0]")

    def test_live_pas_un_dictionnaire(self):
        self.refuse("live: [1]\n")

    def test_source_indicateur_non_hashable(self):
        for src in ("[a]", "{a: b}"):
            with self.subTest(source=src):
                self.refuse(yaml_live(indicateur=f"{{titre: S, source: {src}, format: euros}}"),
                            "live.indicateurs[0]")

    def test_cles_secretes_par_sous_chaine(self):
        for args in ("{access_token: x}", "{client_secret: x}", "{X-Api_Key: x}",
                     "{MyPassword: x}", "{h: {proxy-authorization: x}}"):
            with self.subTest(args=args):
                self.refuse(yaml_live(args=args), "live.sources[solde]")

    def test_run_operations_sans_casse_et_method_texte(self):
        self.refuse(yaml_live(outil="Run_Operations", args="{}"), "live.sources[solde]")
        self.refuse(yaml_live(outil="Run_Operations", args="{operations: [{method: POST}]}"),
                    "live.sources[solde]")
        self.ecrire_yaml(yaml_live(outil="RUN_OPERATIONS", args="{operations: [{method: get}]}"))
        self.assertIsNotNone(charger_config(self.repo).live)
        for m in ("1", "[GET]", "null"):
            with self.subTest(method=m):
                self.refuse(yaml_live(outil="run_operations", args=f"{{operations: [{{method: {m}}}]}}"),
                            "live.sources[solde]")

    def test_prefixes_secrets_sans_casse(self):
        for v in ("bearer abc", "BEARER abc", "SK-1", "GHP_x", "XOXb-1", "eyJhbGciOiJIUzI1", "EYJx", "AKIAIOSFODNN7", "akiax"):
            with self.subTest(valeur=v):
                self.refuse(yaml_live(args=f'{{q: "{v}"}}'), "live.sources[solde]")

    def test_live_null_listes_vides_titre_manquant(self):
        self.ecrire_yaml("live:\n")
        self.assertIsNone(charger_config(self.repo).live)
        self.refuse("live:\n  titre: T\n  sources: []\n  indicateurs: []\n", "live.sources")
        self.refuse("live:\n  titre: T\n  sources:\n    - {id: s, titre: S, connecteur: C, outil: get_x}\n"
                    "  indicateurs: []\n", "live.indicateurs")
        self.refuse(yaml_live().replace("  titre: Trésorerie\n", ""), "live.titre")


if __name__ == "__main__":
    unittest.main()
