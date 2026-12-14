#!/usr/bin/env python3
"""Génère les pages interne et client du tableau de bord d'un projet.

Usage : generer.py [racine]   (par défaut, la racine du repo git courant)
TDB_CONFIG remplace .claude/tableau-de-bord.yaml, TDB_SORTIE remplace .claude/tableau-de-bord/.
"""
import html
import json
import os
import re
import subprocess
import sys
import zlib
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))

from tdb.config import ErreurConfig, charger_config  # noqa: E402
from tdb.documents import lire_documents  # noqa: E402
from tdb.empreinte import empreinte, empreinte_live  # noqa: E402
from tdb.fil import construire_fil, lire_journal  # noqa: E402
from tdb.git_source import lire_commits  # noqa: E402
from tdb.github import lire_prs  # noqa: E402
from tdb.listes import lire_listes  # noqa: E402
from tdb.specs import (DOSSIER_OPENSPEC, DOSSIER_SPECS, lire_markdown_openspec, lire_specs,  # noqa: E402
                       plans_manquants, valider_openspec)
from tdb.vues import controler_fuites, controler_vue, vue_client, vue_interne  # noqa: E402

MODELES = Path(__file__).resolve().parent.parent / "modeles"
ECHEC = ".echec-generation"
AVERTIT_CLIENT = ".avertit-client"
AVERT_CLIENT = ("Vue client désactivée : le yaml a artifacts.client sans vue_client. "
                "Ajouter vue_client: true pour la garder.")
# Forme scp, avec ou sans utilisateur : git@github.com:o/r.git ou github.com:o/r.git.
_SSH = re.compile(r"^(?:[\w.-]+@)?([^:/]+):(.+)$")
# Une clé JSON : chaîne suivie de « : ». Une valeur, elle, n'est jamais suivie de « : ».
_CLE_JSON = re.compile(r'"(?:[^"\\]|\\.)*": ')
COULEURS_DEFAUT = {"Spécifications": "#8E44AD", "Code": "#3498DB", "Tests": "#27AE60",
                   "Documentation": "#D4AC0D", "Infra": "#16A085", "Livraison": "#F39C12",
                   "Organisation": "#95A5A6", "points-ouverts": "#C0392B"}
PALETTE = ["#3498DB", "#8E44AD", "#27AE60", "#F39C12", "#16A085", "#C0392B", "#D4AC0D",
           "#95A5A6", "#DC7633", "#5DADE2"]


def _git(racine: Path, *args: str) -> str | None:
    res = subprocess.run(["git", "-c", "core.quotepath=false", *args], cwd=racine,
                         capture_output=True, text=True, encoding="utf-8")
    return res.stdout.strip() if res.returncode == 0 else None


def url_du_repo(racine: Path) -> str | None:
    """URL https du remote origin, sans identifiants, sans port ni `.git` ; None sans remote."""
    brut = _git(racine, "remote", "get-url", "origin")
    if not brut:
        return None
    m = _SSH.match(brut) if "://" not in brut else None
    if m:  # forme scp : [utilisateur@]hôte:owner/repo.git
        hote, chemin = m.group(1), m.group(2)
    else:
        morceaux = urlsplit(brut)
        if not morceaux.hostname:  # remote local : rien à publier
            return None
        hote, chemin = morceaux.hostname, morceaux.path
    chemin = chemin.strip("/")
    if chemin.endswith(".git"):
        chemin = chemin[:-4]
    return f"https://{hote}/{chemin}"


def branche_courante(racine: Path) -> str:
    return _git(racine, "rev-parse", "--abbrev-ref", "HEAD") or "(aucune)"


def worktrees(racine: Path) -> list[str]:
    """Worktrees autres que le principal, sous la forme « chemin (branche) »."""
    sortie = _git(racine, "worktree", "list", "--porcelain") or ""
    resultat = []
    for bloc in sortie.split("\n\n")[1:]:
        champs = dict(l.split(" ", 1) for l in bloc.splitlines() if " " in l)
        if "worktree" in champs:
            branche = champs.get("branch", "détachée").removeprefix("refs/heads/")
            resultat.append(f"{champs['worktree']} ({branche})")
    return resultat


def couleurs(domaines) -> dict[str, str]:
    """Couleur stable par domaine : fixe pour les domaines par défaut, sinon tirée du nom."""
    return {d: COULEURS_DEFAUT.get(d) or PALETTE[zlib.crc32(d.encode("utf-8")) % len(PALETTE)]
            for d in sorted(set(domaines))}


def injection(donnees: dict, titre: str) -> tuple[str, str]:
    """Texte injecté dans la page : le JSON, chaque `<` échappé, et le titre échappé."""
    return json.dumps(donnees, ensure_ascii=False).replace("<", "\\u003c"), html.escape(titre)


def rendre(modele: str, json_page: str, titre_html: str) -> str:
    """Gabarit complété : CSS et JS communs, puis données, puis titre (page autonome)."""
    page = (MODELES / modele).read_text(encoding="utf-8")
    page = page.replace("__CSS_COMMUN__", (MODELES / "commun.css").read_text(encoding="utf-8").strip(), 1)
    page = page.replace("__JS_COMMUN__", (MODELES / "commun.js").read_text(encoding="utf-8").strip(), 1)
    # Rendu markdown : seul le gabarit interne porte ces marques, la page client n'en reçoit rien.
    for marque, nom in (("__CSS_MARKDOWN__", "markdown.css"), ("__JS_MARKDOWN__", "markdown.js")):
        if marque in page:
            page = page.replace(marque, (MODELES / nom).read_text(encoding="utf-8").strip(), 1)
    # Les données d'abord : le titre, placé avant le script, prend la première occurrence restante.
    page = page.replace("__DONNEES__", json_page, 1)
    return page.replace("__TITRE__", titre_html, 1)


def _ecrire(dossier: Path, vue: str, page: str) -> None:
    (dossier / f"{vue}.html").write_text(page, encoding="utf-8")
    (dossier / f".genere-{vue}").write_text(empreinte(page) + "\n", encoding="utf-8")


def _sortie(racine: Path) -> Path:
    return Path(os.environ.get("TDB_SORTIE") or racine / ".claude" / "tableau-de-bord")


def _marquer_echec(sortie: Path, message: str) -> None:
    """`.echec-generation` : lu par la fin de tour, qui signale l'échec (le hook git, lui, se tait)."""
    try:
        sortie.mkdir(parents=True, exist_ok=True)
        (sortie / ECHEC).write_text(message + "\n", encoding="utf-8")
    except OSError:
        pass


def generer(racine: Path, executer=subprocess.run, maintenant: str | None = None) -> int:
    racine = Path(racine)
    sortie = _sortie(racine)
    try:
        code = _generer(racine, sortie, executer, maintenant)
    except Exception as e:
        _marquer_echec(sortie, f"{type(e).__name__} : {e}")
        raise
    if code == 0:
        (sortie / ECHEC).unlink(missing_ok=True)
    return code


def _generer(racine: Path, sortie: Path, executer, maintenant: str | None) -> int:
    try:
        config = charger_config(racine)
    except ErreurConfig as e:
        message = f"Configuration invalide, champ « {e.champ} » : {e.message}"
        print(message, file=sys.stderr)
        _marquer_echec(sortie, message)
        return 1
    genere = maintenant or datetime.now().strftime("%Y-%m-%d %H:%M")
    sortie.mkdir(parents=True, exist_ok=True)

    # Une source absente par choix (repo sans remote, projet sans specs) n'est pas un avertissement :
    # seul ce qui aurait dû marcher et a échoué en est un.
    avertissements = []
    url_repo = url_du_repo(racine)
    commits = lire_commits(racine, config.depuis)
    # compte_gh: false (réponse « aucun » à l'init) : PR et CI sautées par choix, donc sans avertissement.
    lire_gh = url_repo and config.compte_gh is not False
    prs, avert_gh = lire_prs(racine, config.compte_gh, executer=executer) if lire_gh else ([], None)
    if avert_gh:
        avertissements.append(avert_gh)
    # Un yaml qui a artifacts.client sans la clé vue_client perd sa vue client (défaut : false).
    perte_client = config.client_declare and not config.vue_client_explicite
    if perte_client:
        avertissements.append(AVERT_CLIENT)
    avertissements += [f"plans : fichier introuvable dans le repo ({c})"
                       for c in plans_manquants(racine, config.plans)]
    specs = lire_specs(racine, [p for p in prs if p.etat == "merged"],
                       [p for p in prs if p.etat == "open"], valider=valider_openspec,
                       declares=config.plans)
    documents = lire_documents(racine, config, prs)
    fil = construire_fil(commits, prs, lire_journal(racine), config, url_repo)

    listes, avert_listes = lire_listes(racine, config.listes)
    avertissements += avert_listes
    interne = vue_interne(config, commits, specs, fil, documents, prs, avertissements,
                          branche_courante(racine), worktrees(racine), url_repo, genere,
                          markdown=lire_markdown_openspec(racine), listes=listes)
    interne["couleurs"] = couleurs(list(config.domaines) + [a.domaine for a in fil])
    json_page, titre = injection(interne, f"Tableau de bord · {config.nom}")
    _ecrire(sortie, "interne", rendre("interne.html", json_page, titre))
    # Lu par la fin de tour, qui le signale même quand la vue client est désactivée.
    if perte_client:
        (sortie / AVERTIT_CLIENT).write_text(AVERT_CLIENT + "\n", encoding="utf-8")
    else:
        (sortie / AVERTIT_CLIENT).unlink(missing_ok=True)
    # Vue live : seule l'empreinte du bloc compte. `.publie-live` reste, il dit ce qui est en ligne.
    if config.live:
        (sortie / ".genere-live").write_text(empreinte_live(config.live) + "\n", encoding="utf-8")
    else:
        (sortie / ".genere-live").unlink(missing_ok=True)

    if not config.vue_client:
        # .genere-client d'abord : sans lui, a-publier.sh ne propose jamais la page client.
        for reste in (".genere-client", "client.html", ".bloque-client", ".signale-bloque-client"):
            (sortie / reste).unlink(missing_ok=True)
        return 0

    # Fail closed : l'ancienne page client a été contrôlée avec l'ancienne config et les
    # anciennes données. Elle part avant tout contrôle ; seule une page saine est réécrite.
    # Si le contrôle lève une exception ou bloque, il ne reste aucune page client à publier.
    for perime in (".genere-client", "client.html"):
        (sortie / perime).unlink(missing_ok=True)
    client = vue_client(config, specs, fil, documents, genere)
    fuites = controler_vue(client, config, url_repo)
    # Couleurs ajoutées après le contrôle : seulement les domaines publics présents dans le fil.
    json_page, titre = injection({**client, "couleurs": couleurs(a["domaine"] for a in client["fil"])},
                                 f"{config.nom} · avancement")
    if not fuites:
        # Second filet, sur le seul texte injecté : ni le gabarit (CSS, JS) ni les clés
        # fixes du JSON (« projet », « fil »…) ne sont des données.
        fuites = controler_fuites(_CLE_JSON.sub(" ", json_page) + "\n" + titre, config, url_repo)
    bloque = sortie / ".bloque-client"  # lu par la fin de tour pour signaler le blocage
    if fuites:
        motifs = ", ".join(fuites)
        with open(sortie / "erreurs.log", "a", encoding="utf-8") as log:
            log.write(f"{genere} vue client bloquée : {motifs}\n")
        bloque.write_text(motifs + "\n", encoding="utf-8")
        # Seulement dans un terminal : le hook git envoie stderr dans erreurs.log.
        if sys.stderr.isatty():
            print(f"Attention : vue client non écrite ({motifs}). Détail dans "
                  f"{sortie / 'erreurs.log'}", file=sys.stderr)
    else:
        _ecrire(sortie, "client", rendre("client.html", json_page, titre))
        bloque.unlink(missing_ok=True)
    return 0


def _verifier_config(racine: Path) -> int:
    """Vérifie la config sans rien écrire. Sort 0 si valide, 1 sinon."""
    try:
        charger_config(racine)
    except ErreurConfig as e:
        message = f"Configuration invalide, champ « {e.champ} » : {e.message}"
        print(message, file=sys.stderr)
        return 1
    print("Configuration valide")
    return 0


def main(argv: list[str]) -> int:
    # Reconnaître --verifier-config en premier argument
    verifier_config = False
    reste = argv
    if argv and argv[0] == "--verifier-config":
        verifier_config = True
        reste = argv[1:]

    if reste:
        racine = Path(reste[0])
    else:
        top = _git(Path.cwd(), "rev-parse", "--show-toplevel")
        if not top:
            print("generer.py : pas dans un repo git", file=sys.stderr)
            return 1
        racine = Path(top)

    if verifier_config:
        return _verifier_config(racine.resolve())
    return generer(racine.resolve())


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
