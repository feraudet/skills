"""Vues interne et client du tableau de bord, et contrôle des fuites de la vue client."""
import re
import unicodedata
from dataclasses import asdict
from datetime import datetime

from tdb.config import DOMAINE_POINTS_OUVERTS, Config
from tdb.documents import Document
from tdb.fil import Action
from tdb.git_source import Commit
from tdb.github import PR
from tdb.specs import Spec

# Liste blanche de la vue client : seules ces clés sortent, rien d'autre.
CHAMPS_CLIENT = {
    "projet": str,
    "specs": [{"titre": str, "etat": str, "faites": int, "nb": int}],
    "fil": [{"date": str, "domaine": str, "titre": str}],
    "documents": [{"famille": str, "titre": str, "url": str, "date": str}],
    "prochaines": [{"titre": str, "etat": str}],
    "a_venir": [{"titre": str, "etat": str, "resume": str, "lien": str}],
    "genere": str,
}

ETATS_A_VENIR = ("spec", "plan", "en cours")

# Les specs n'entrent dans la vue client que si ce domaine est public (décision du 2026-10-10).
DOMAINE_SPECS = "Spécifications"


def _maintenant() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M")


def _filtrer(element: dict, modele: dict) -> dict:
    return {cle: element[cle] for cle in modele}


def vue_client(config: Config, specs: list[Spec], fil: list[Action],
               documents: list[Document], genere: str | None = None) -> dict:
    modele_spec = CHAMPS_CLIENT["specs"][0]
    modele_fil = CHAMPS_CLIENT["fil"][0]
    modele_doc = CHAMPS_CLIENT["documents"][0]
    modele_proch = CHAMPS_CLIENT["prochaines"][0]
    if DOMAINE_SPECS not in config.domaines_publics:
        specs = []  # ni titres, ni états, ni décomptes (KPI « Livré » compris)
    specs = [s for s in specs if s.etat != "archivée"]  # spec archivée : ni livrée ni à venir
    return {
        "projet": config.nom,
        "specs": [_filtrer(asdict(s), modele_spec) for s in specs],
        "fil": [_filtrer(asdict(a), modele_fil) for a in fil
                if a.public is True and a.domaine != DOMAINE_POINTS_OUVERTS],
        "documents": [_filtrer(asdict(d), modele_doc) for d in documents
                      if d.public is True and d.url is not None],
        "prochaines": [_filtrer(asdict(s), modele_proch) for s in specs
                       if s.etat in ETATS_A_VENIR],
        # Seul le booléen `true` publie un projet prévu, comme une entrée du journal.
        "a_venir": [_filtrer(p, CHAMPS_CLIENT["a_venir"][0]) for p in config.a_venir
                    if p.get("public") is True],
        "genere": genere or _maintenant(),
    }


def vue_interne(config: Config, commits: list[Commit], specs: list[Spec], fil: list[Action],
                documents: list[Document], prs: list[PR], avertissements: list[str],
                branche: str, worktrees: list[str], url_repo: str | None = None,
                genere: str | None = None, markdown: list[dict] | None = None,
                listes: list[dict] | None = None) -> dict:
    """`markdown` : textes des fichiers OpenSpec (`lire_markdown_openspec`), vue interne seulement."""
    ouvertes = [p for p in prs if p.etat == "open"]  # github.py met l'état en minuscules
    dernier = commits[0] if commits else None
    points = [{"texte": p, "source": s.fichier} for s in specs for p in s.points_ouverts]
    # Questions ouvertes de design.md : vue interne seulement, la source est le design.md du change.
    points += [{"texte": q, "source": s.fichier.rsplit("/", 1)[0] + "/design.md"}
               for s in specs for q in s.questions]
    points += [{"texte": a.titre, "source": "journal"} for a in fil
               if a.domaine == DOMAINE_POINTS_OUVERTS]
    vue = {
        "en_bref": {
            "projet": config.nom,
            "branche": branche,
            "dernier_commit": asdict(dernier) if dernier else None,
            "livrees": sum(1 for s in specs if s.etat == "livrée"),
            "nb_specs": sum(1 for s in specs if s.etat != "archivée"),
            "archivees": sum(1 for s in specs if s.etat == "archivée"),
            "prs_ouvertes": len(ouvertes),
        },
        "specs": [asdict(s) for s in specs],
        "fil": [asdict(a) for a in fil if a.domaine != DOMAINE_POINTS_OUVERTS
                and (config.fil_domaines is None or a.domaine in config.fil_domaines)],
        "documents": [asdict(d) for d in documents],
        "en_cours": {
            "branche": branche,
            "worktrees": list(worktrees),
            "prs": [asdict(p) for p in ouvertes],
            "taches": [{"titre": s.titre, "plan": s.suivi or s.plan, "faites": s.faites, "nb": s.nb}
                       for s in specs if (s.suivi or s.plan) and s.faites < s.nb and s.etat != "archivée"],
        },
        "points_ouverts": points,
        "a_venir": [dict(p) for p in config.a_venir],
        "markdown": list(markdown or []),
        "reperes": {
            "url_repo": url_repo,
            "url_interne": config.url_interne,
            "url_client": config.url_client,
            "vue_client": config.vue_client,
            "commandes": ["/tableau-de-bord", "/tableau-de-bord init"],
            "avertissements": list(avertissements),
            "genere": genere or _maintenant(),
        },
    }
    # Clé absente sans `sections` dans le yaml : la page montre toutes les sections non vides.
    if config.sections is not None:
        vue["sections"] = list(config.sections)
    # Listes lues dans un fichier du projet (`lire_listes`) : vue interne seulement.
    if listes:
        vue["listes"] = list(listes)
    # Clé absente sans live.url : les pages et empreintes des projets sans live ne bougent pas.
    if config.live and config.live.get("url"):
        vue["reperes"]["live"] = {"url": config.live["url"], "titre": config.live["titre"],
                                  "sources": [src["titre"] for src in config.live["sources"]]}
    return vue


_CHEMINS = re.compile(r"/user[s]/|/home/|~/", re.IGNORECASE)
_MAIL = re.compile(r"[\w.+-]+(?:@|%40)[\w-]+\.[\w.]+", re.IGNORECASE)
_HEX = re.compile(r"(?<![0-9a-f])[0-9a-f]{7,40}(?![0-9a-f])", re.IGNORECASE)
_ARTIFACT = re.compile(r"https?://claude\.ai/(?:code/)?artifact/[A-Za-z0-9-]+", re.IGNORECASE)
_URL_FORGE = re.compile(r"^https?://[^/]+/([^/]+/[^/]+)$")


def _plat(texte: str) -> str:
    """Sans accents et sans casse, pour comparer « Élodie » et « elodie »."""
    decompose = unicodedata.normalize("NFKD", texte)
    return "".join(c for c in decompose if not unicodedata.combining(c)).casefold()


def _est_hash(mot: str) -> bool:
    # Un hash mêle chiffres et lettres a-f : ni une date, ni un nombre, ni un mot comme « deadbeef ».
    return any(c.isdigit() for c in mot) and any(c in "abcdef" for c in mot.lower())


def _formes_repo(url_repo: str) -> list[str]:
    """L'URL du repo sans `.git` ni `/` final, et le chemin `owner/repo` pour une forge."""
    url = url_repo.strip().rstrip("/")
    if url.endswith(".git"):
        url = url[:-4]
    url = url.rstrip("/")
    formes = [url.casefold()]
    m = _URL_FORGE.match(url)
    if m:
        formes.append(m.group(1).casefold())
    return [f for f in formes if f]


def _formes_artifact(url: str) -> list[str]:
    """L'URL d'un Artifact sans `/` final, et son identifiant seul s'il est assez long pour être sûr."""
    url = url.strip().rstrip("/")
    ident = url.rsplit("/", 1)[-1]
    return [f.casefold() for f in (url, ident if len(ident) >= 16 else "") if f]


def controler_fuites(texte: str, config: Config, url_repo: str | None) -> list[str]:
    """Motifs interdits trouvés dans un texte brut.

    Le texte est lu tel quel : une forme échappée (`\\u00e9`, `\\/`) peut y passer.
    Le contrôle qui fait foi est `controler_vue`, sur les données décodées de la vue ;
    celui-ci sert en plus sur la page produite.
    """
    trouves = [f"chemin local : {m}" for m in _CHEMINS.findall(texte)]
    trouves += [f"adresse mail : {m}" for m in _MAIL.findall(texte)]
    # L'identifiant d'un Artifact mêle lettres et chiffres : « 7196CF1 » n'y est pas un hash.
    sans_artifacts = _ARTIFACT.sub(" ", texte)
    trouves += [f"hash de commit : {m}" for m in _HEX.findall(sans_artifacts) if _est_hash(m)]
    bas = texte.casefold()
    if url_repo:
        trouves += [f"URL du repo : {f}" for f in _formes_repo(url_repo) if f in bas]
    if config.url_interne:
        trouves += [f"URL de la vue interne : {f}" for f in _formes_artifact(config.url_interne) if f in bas]
    plat = _plat(texte)
    trouves += [f"mot interdit : {mot}" for mot in config.interdits
                if mot and _plat(str(mot)) in plat]
    return trouves


def _chaines(valeur):
    if isinstance(valeur, str):
        yield valeur
    elif isinstance(valeur, dict):
        for v in valeur.values():
            yield from _chaines(v)
    elif isinstance(valeur, (list, tuple, set)):
        for v in valeur:
            yield from _chaines(v)


def controler_vue(vue: dict, config: Config, url_repo: str | None) -> list[str]:
    """Contrôle qui fait foi : chaque chaîne de la vue, décodée, passe par `controler_fuites`."""
    trouves: list[str] = []
    for chaine in _chaines(vue):
        for motif in controler_fuites(chaine, config, url_repo):
            if motif not in trouves:
                trouves.append(motif)
    return trouves
