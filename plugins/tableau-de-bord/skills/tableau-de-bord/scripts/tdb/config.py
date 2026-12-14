"""Lecture de .claude/tableau-de-bord.yaml avec valeurs par défaut."""
import os
import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

DOMAINES_DEFAUT = ["Spécifications", "Code", "Tests", "Documentation", "Infra",
                   "Livraison", "Organisation"]

# Domaine réservé du journal : toujours accepté, jamais dans le fil ni dans la vue client.
# Ses entrées vont dans la section « Points ouverts » de la vue interne.
DOMAINE_POINTS_OUVERTS = "points-ouverts"

REGLES_DEFAUT = [
    ("docs/superpowers/specs/**", "Spécifications"),
    ("docs/superpowers/plans/**", "Spécifications"),
    ("tests/**", "Tests"),
    ("**/*test*", "Tests"),
    ("docs/**", "Documentation"),
    ("*.md", "Documentation"),
    (".github/**", "Infra"),
    ("infra/**", "Infra"),
    ("*.tf", "Infra"),
    (".claude/**", "Organisation"),
    ("**", "Code"),
]

# Mode live : le bloc `live` ne sert qu'à lire. Voir docs/spec-mode-live.md.
PREFIXES_LECTURE = ("get", "list", "search", "query", "read", "find", "fetch", "describe")
VERBES_ECRITURE = frozenset((
    "add", "append", "apply", "archive", "assign", "batch", "clear", "close", "copy", "create",
    "delete", "deploy", "disable", "drop", "edit", "enable", "execute", "exec", "import", "insert",
    "invite", "label", "mark", "merge", "modify", "move", "patch", "post", "publish", "purge", "put",
    "remove", "rename", "replace", "reply", "reset", "restore", "revoke", "run", "save", "schedule",
    "send", "set", "share", "submit", "trash", "trigger", "unlabel", "untrash", "update", "upload",
    "upsert", "write",
))
CLES_SECRETES = ("token", "password", "secret", "api_key", "authorization")
PREFIXES_SECRETS = ("sk-", "ghp_", "xox", "bearer ", "eyj", "akia")  # comparés en minuscules
ID_SOURCE = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
FORMATS_LIVE = ("euros", "nombre", "date", "texte")


class ErreurConfig(Exception):
    def __init__(self, champ: str, message: str):
        super().__init__(f"{champ} : {message}")
        self.champ = champ
        self.message = message


@dataclass
class Config:
    racine: Path
    nom: str
    compte_gh: str | None | bool = None  # False : PR et CI sautées (réponse « aucun »)
    domaines: list[str] = field(default_factory=lambda: list(DOMAINES_DEFAUT))
    regles: list[tuple[str, str]] = field(default_factory=lambda: list(REGLES_DEFAUT))
    domaines_publics: set[str] = field(default_factory=set)
    documents_publics: list[str] = field(default_factory=list)
    interdits: list[str] = field(default_factory=list)
    deploiements: list[str] = field(default_factory=list)
    url_interne: str | None = None
    url_client: str | None = None
    depuis: str | None = None
    vue_client: bool = False
    vue_client_explicite: bool = False  # la clé `vue_client` est écrite dans le yaml
    client_declare: bool = False  # le yaml a `artifacts.client` (même si la vue client est coupée)
    titres_artifacts: dict[str, str] = field(default_factory=dict)  # {url: titre} imposé
    # Projets prévus : {titre, etat, resume, lien, public}. Vue client : seulement public: true.
    a_venir: list[dict] = field(default_factory=list)
    # Mode live normalisé (voir _live) ; None sans clé `live`.
    live: dict | None = None
    sections: list[str] | None = None  # sections de la vue interne à garder (toutes si None)
    fil_domaines: list[str] | None = None  # domaines gardés dans le fil interne (tous si None)
    listes: list[dict] = field(default_factory=list)  # [{id, titre, fichier}] : sections lues dans un JSON
    plans: list[dict] = field(default_factory=list)  # [{spec, plan}] : spec et plan à un chemin libre du repo


def _liste(brut: dict, champ: str) -> list:
    valeur = brut.get(champ) or []
    if not isinstance(valeur, list):
        raise ErreurConfig(champ, "une liste est attendue")
    return valeur


def _interdits(brut: dict) -> list[str]:
    """Mots interdits : des textes non vides. YAML lit `no`, `on` ou `~` comme booléen ou
    null : sans erreur, le mot serait sauté par le contrôle des fuites sans que rien ne le dise."""
    mots = []
    for mot in _liste(brut, "interdits"):
        if isinstance(mot, bool) or not isinstance(mot, (str, int, float)) or not str(mot).strip():
            raise ErreurConfig("interdits", f"chaque mot est un texte non vide, entre guillemets "
                                            f"au besoin (reçu : {mot!r})")
        mots.append(str(mot))
    return mots


def _titres_artifacts(brut: dict) -> dict[str, str]:
    """Titres imposés `{url: titre}` : des textes non vides des deux côtés."""
    valeur = brut.get("titres_artifacts") or {}
    if not isinstance(valeur, dict):
        raise ErreurConfig("titres_artifacts", "un dictionnaire {url: titre} est attendu")
    for url, titre in valeur.items():
        for v in (url, titre):
            if not isinstance(v, str) or not v.strip():
                raise ErreurConfig("titres_artifacts", f"URL et titre sont des textes non vides "
                                                       f"(reçu : {url!r}: {titre!r})")
    return {url.strip(): titre for url, titre in valeur.items()}


def _a_venir(brut: dict) -> list[dict]:
    """Projets prévus. `titre` obligatoire ; `etat` (« idée » par défaut), `resume` et `lien`
    (http ou https) facultatifs ; `public` vaut le booléen `true` ou rien (comme le journal)."""
    projets = []
    for p in _liste(brut, "a_venir"):
        if not isinstance(p, dict):
            raise ErreurConfig("a_venir", f"chaque projet est un dictionnaire (reçu : {p!r})")
        titre = p.get("titre")
        if not isinstance(titre, str) or not titre.strip():
            raise ErreurConfig("a_venir", f"chaque projet a un titre non vide (reçu : {p!r})")
        for champ in ("etat", "resume"):
            if p.get(champ) is not None and not isinstance(p[champ], str):
                raise ErreurConfig("a_venir", f"« {champ} » est un texte ({titre})")
        lien = p.get("lien")
        if lien is not None and (not isinstance(lien, str) or not lien.startswith(("http://", "https://"))):
            raise ErreurConfig("a_venir", f"le lien commence par http:// ou https:// ({titre})")
        public = p.get("public", False)
        if not isinstance(public, bool):
            raise ErreurConfig("a_venir", f"« public » vaut true ou false ({titre})")
        projets.append({"titre": titre.strip(), "etat": (p.get("etat") or "idée").strip(),
                        "resume": (p.get("resume") or "").strip(), "lien": lien, "public": public})
    return projets


def _secret_dans(valeur, chemin: str = "args") -> str | None:
    """Chemin du premier secret trouvé dans `valeur` (dicts et listes, à toute profondeur)."""
    if isinstance(valeur, dict):
        for cle, v in valeur.items():
            if any(m in str(cle).lower() for m in CLES_SECRETES):
                return f"{chemin}.{cle}"
            trouve = _secret_dans(v, f"{chemin}.{cle}")
            if trouve:
                return trouve
    elif isinstance(valeur, list):
        for i, v in enumerate(valeur):
            trouve = _secret_dans(v, f"{chemin}[{i}]")
            if trouve:
                return trouve
    elif isinstance(valeur, str) and valeur.lstrip().lower().startswith(PREFIXES_SECRETS):
        return chemin
    return None


def _texte(valeur) -> bool:
    return isinstance(valeur, str) and bool(valeur.strip())


def _mots_de_l_outil(outil: str) -> list[str]:
    """Découpe un nom d'outil en mots : `_`, `-`, `.` et camelCase (`readDocument` → read, document)."""
    avec_espaces = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", outil)
    return [m for m in re.split(r"[\s_.\-]+", avec_espaces.lower()) if m]


def _outil_en_lecture(outil: str) -> bool:
    """Liste blanche : le premier mot du nom, ou le deuxième après un préfixe de connecteur
    (`slack_`, `gmail_`), est exactement un verbe de lecture, et aucun mot n'est un verbe
    d'écriture (`get_and_delete_x` est refusé)."""
    mots = _mots_de_l_outil(outil)
    if not mots or any(m in VERBES_ECRITURE for m in mots):
        return False
    return mots[0] in PREFIXES_LECTURE or (len(mots) > 1 and mots[1] in PREFIXES_LECTURE)


def _source_live(s, vus: set) -> dict:
    if not isinstance(s, dict):
        raise ErreurConfig("live", f"live.sources : chaque source est un dictionnaire (reçu : {s!r})")
    sid = s.get("id")
    if not isinstance(sid, str) or not ID_SOURCE.match(sid):
        raise ErreurConfig("live", f"live.sources[{sid}] : id de 1 à 64 caractères parmi "
                                   f"A-Z a-z 0-9 _ -")
    nom = f"live.sources[{sid}]"
    if sid in vus:
        raise ErreurConfig("live", f"{nom} : id déjà utilisé")
    vus.add(sid)
    for champ in ("titre", "connecteur", "outil"):
        if not _texte(s.get(champ)):
            raise ErreurConfig("live", f"{nom} : « {champ} » est un texte non vide")
    description = s.get("description")
    if description is not None and not isinstance(description, str):
        raise ErreurConfig("live", f"{nom} : « description » est un texte")
    args = s.get("args")
    if args is None:
        args = {}
    if not isinstance(args, dict):
        raise ErreurConfig("live", f"{nom} : « args » est un dictionnaire")
    outil = s["outil"].strip()
    if outil.lower() != "run_operations" and not _outil_en_lecture(outil):
        raise ErreurConfig("live", f"{nom} : l'outil « {outil} » n'est pas reconnu comme une lecture "
                                   f"(son nom commence par {', '.join(PREFIXES_LECTURE)}), "
                                   f"seule la lecture est permise")
    if outil.lower() == "run_operations":
        operations = args.get("operations")
        if (not isinstance(operations, list) or not operations
                or not all(isinstance(o, dict) and isinstance(o.get("method"), str)
                           and o["method"].strip().upper() == "GET" for o in operations)):
            raise ErreurConfig("live", f"{nom} : run_operations demande args.operations, "
                                       f"une liste dont chaque opération a method GET")
    secret = _secret_dans(args)
    for champ, valeur in (("titre", s["titre"]), ("description", description or ""),
                          ("connecteur", s["connecteur"]), ("outil", outil)):
        if _secret_dans(valeur, champ):
            secret = champ
    if secret:
        raise ErreurConfig("live", f"{nom} : secret refusé dans {secret} (la source est visible "
                                   f"de toute personne qui ouvre l'Artifact)")
    return {"id": sid, "titre": s["titre"].strip(), "description": (description or "").strip(),
            "connecteur": s["connecteur"].strip(), "outil": outil, "args": args}


def _live(brut: dict) -> dict | None:
    """Bloc `live` : {titre, url, sources, indicateurs}. Lecture seule, sans secret dans `args`."""
    if "live" not in brut or brut["live"] is None:
        return None
    live = brut["live"]
    if not isinstance(live, dict):
        raise ErreurConfig("live", "un dictionnaire est attendu")
    if not _texte(live.get("titre")):
        raise ErreurConfig("live", "live.titre est un texte non vide")
    url = live.get("url")
    if url is not None and not isinstance(url, str):
        raise ErreurConfig("live", "live.url est un texte")
    sources_brutes = live.get("sources")
    if not isinstance(sources_brutes, list) or not sources_brutes:
        raise ErreurConfig("live", "live.sources est une liste non vide")
    vus: set = set()
    sources = [_source_live(s, vus) for s in sources_brutes]
    indicateurs_bruts = live.get("indicateurs")
    if not isinstance(indicateurs_bruts, list) or not indicateurs_bruts:
        raise ErreurConfig("live", "live.indicateurs est une liste non vide")
    indicateurs = []
    for i, ind in enumerate(indicateurs_bruts):
        nom = f"live.indicateurs[{i}]"
        if not isinstance(ind, dict):
            raise ErreurConfig("live", f"{nom} : un dictionnaire est attendu")
        if not _texte(ind.get("titre")):
            raise ErreurConfig("live", f"{nom} : « titre » est un texte non vide")
        if not isinstance(ind.get("source"), str) or ind["source"] not in vus:
            raise ErreurConfig("live", f"{nom} : source inconnue ({ind.get('source')!r})")
        if ind.get("format") not in FORMATS_LIVE:
            raise ErreurConfig("live", f"{nom} : format parmi {', '.join(FORMATS_LIVE)} "
                                       f"(reçu : {ind.get('format')!r})")
        champ = ind.get("champ")
        if champ is not None and not _texte(champ):
            raise ErreurConfig("live", f"{nom} : « champ » est un texte non vide")
        indicateurs.append({"titre": ind["titre"].strip(), "source": ind["source"],
                            "champ": champ.strip() if champ else None, "format": ind["format"]})
    return {"titre": live["titre"].strip(), "url": url, "sources": sources,
            "indicateurs": indicateurs}


SECTIONS_INTERNES = ("bref", "specs", "openspec", "fait", "documents", "cours", "avenir", "points", "reperes")


def _liste_choisie(brut: dict, champ: str, permis) -> list[str] | None:
    """Liste non vide de valeurs prises dans `permis`, ou None si la clé est absente."""
    if champ not in brut:
        return None
    valeur = brut[champ]
    if not isinstance(valeur, list) or not valeur:
        raise ErreurConfig(champ, "une liste non vide est attendue")
    for v in valeur:
        if v not in permis:
            raise ErreurConfig(champ, f"valeur inconnue : {v} (permis : {', '.join(permis)})")
    return list(valeur)


_ID_LISTE = re.compile(r"[a-z][a-z0-9-]{0,30}")


def _listes(brut: dict) -> list[dict]:
    """`listes` : [{id, titre, fichier}], fichier relatif au repo et sans `..`."""
    listes, vus = [], set()
    for l in _liste(brut, "listes"):
        if not isinstance(l, dict) or not all(_texte(l.get(c)) for c in ("id", "titre", "fichier")):
            raise ErreurConfig("listes", f"chaque liste a un id, un titre et un fichier (reçu : {l!r})")
        ident, fichier = l["id"], l["fichier"]
        if not _ID_LISTE.fullmatch(ident) or ident in SECTIONS_INTERNES or ident in vus:
            raise ErreurConfig("listes", f"id en minuscules, unique, différent d'une section ({ident})")
        if Path(fichier).is_absolute() or ".." in Path(fichier).parts:
            raise ErreurConfig("listes", f"le fichier est un chemin relatif au repo ({fichier})")
        vus.add(ident)
        listes.append({"id": ident, "titre": l["titre"], "fichier": fichier})
    return listes


def _chemin_relatif(valeur) -> bool:
    """Chemin relatif au repo, sans remontée : `docs/SPEC.md` oui, `/etc/x` ou `../x` non."""
    if not isinstance(valeur, str) or not valeur.strip():
        return False
    chemin = Path(valeur)
    return not chemin.is_absolute() and ".." not in chemin.parts


def _plans(brut: dict) -> list[dict]:
    """Specs et plans hors de docs/superpowers : `[{spec, plan}]`, `plan` facultatif."""
    plans = []
    for p in _liste(brut, "plans"):
        if not isinstance(p, dict) or not _chemin_relatif(p.get("spec")):
            raise ErreurConfig("plans", f"chaque entrée a un `spec` relatif au repo (reçu : {p!r})")
        plan = p.get("plan")
        if plan is not None and not _chemin_relatif(plan):
            raise ErreurConfig("plans", f"`plan` est un chemin relatif au repo (reçu : {plan!r})")
        plans.append({"spec": p["spec"].strip(), "plan": plan.strip() if plan else None})
    return plans


def charger_config(racine: Path) -> Config:
    racine = Path(racine)
    # TDB_CONFIG : chemin d'un autre yaml, pour générer sans rien écrire dans le repo.
    fichier = Path(os.environ.get("TDB_CONFIG") or racine / ".claude" / "tableau-de-bord.yaml")
    brut = {}
    if fichier.exists():
        try:
            brut = yaml.safe_load(fichier.read_text(encoding="utf-8")) or {}
        except yaml.YAMLError as e:
            raise ErreurConfig("yaml", f"fichier illisible ({e})") from e
        if not isinstance(brut, dict):
            raise ErreurConfig("yaml", "un dictionnaire est attendu")

    domaines = [d for d in _liste(brut, "domaines") if d != DOMAINE_POINTS_OUVERTS] or list(DOMAINES_DEFAUT)
    regles = []
    for r in _liste(brut, "regles"):
        if not isinstance(r, dict) or "motif" not in r or "domaine" not in r:
            raise ErreurConfig("regles", "chaque règle porte un motif et un domaine")
        if r["domaine"] not in domaines:
            raise ErreurConfig("regles", f"domaine inconnu : {r['domaine']}")
        regles.append((str(r["motif"]), r["domaine"]))
    # Règles par défaut : seulement celles dont le domaine existe. Le fourre-tout
    # ("**") est toujours gardé : s'il visait un domaine absent, il va au dernier domaine.
    for motif, domaine in REGLES_DEFAUT:
        if domaine in domaines:
            regles.append((motif, domaine))
        elif motif == "**":
            regles.append((motif, domaines[-1]))

    vue_client = brut.get("vue_client", False)
    if not isinstance(vue_client, bool):
        raise ErreurConfig("vue_client", "true ou false est attendu")

    publics = set()
    if vue_client:  # sans vue client, ces champs sont ignorés, même invalides
        publics = set(_liste(brut, "domaines_publics"))
        if DOMAINE_POINTS_OUVERTS in publics:
            raise ErreurConfig("domaines_publics", f"{DOMAINE_POINTS_OUVERTS} ne va jamais dans la vue client")
        inconnus = publics - set(domaines)
        if inconnus:
            raise ErreurConfig("domaines_publics", f"domaine inconnu : {sorted(inconnus)[0]}")

    artifacts = brut.get("artifacts") or {}
    if not isinstance(artifacts, dict):
        raise ErreurConfig("artifacts", "un dictionnaire interne/client est attendu")
    depuis = brut.get("depuis")
    listes = _listes(brut)
    compte_gh = brut.get("compte_gh")
    if compte_gh is not None and compte_gh is not False and not (isinstance(compte_gh, str) and compte_gh.strip()):
        raise ErreurConfig("compte_gh", "un nom de compte gh, ou false pour ne lire ni PR ni CI")

    return Config(
        racine=racine,
        nom=brut.get("nom") or racine.name,
        compte_gh=compte_gh,
        domaines=domaines,
        regles=regles,
        domaines_publics=publics,
        documents_publics=_liste(brut, "documents_publics") if vue_client else [],
        interdits=_interdits(brut) if vue_client else [],
        deploiements=_liste(brut, "deploiements"),
        url_interne=artifacts.get("interne"),
        url_client=artifacts.get("client") if vue_client else None,
        depuis=str(depuis) if depuis is not None else None,
        vue_client=vue_client,
        vue_client_explicite="vue_client" in brut,
        client_declare=bool(artifacts.get("client")),
        titres_artifacts=_titres_artifacts(brut),
        a_venir=_a_venir(brut),
        live=_live(brut),
        sections=_liste_choisie(brut, "sections", SECTIONS_INTERNES + tuple(l["id"] for l in listes)),
        fil_domaines=_liste_choisie(brut, "fil_domaines", domaines),
        listes=listes,
        plans=_plans(brut),
    )
