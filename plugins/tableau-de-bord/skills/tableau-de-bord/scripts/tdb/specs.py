"""Lecture des specs, plans et ledgers SDD : état et avancement de chaque spec."""
import codecs
import re
import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Iterable

# Le type PR est défini dans tdb.github ; on ne lit que .titre, .corps et .numero (duck typing).

DOSSIER_SPECS = "docs/superpowers/specs"
DOSSIER_PLANS = "docs/superpowers/plans"
DOSSIER_OPENSPEC = "openspec/changes"
TITRES_GENERIQUES = {"proposal", "proposition"}


@dataclass
class Spec:
    fichier: str
    titre: str
    date: str
    plan: str | None
    faites: int
    nb: int
    etat: str  # "spec", "plan", "en cours", "livrée" ou "archivée" (change OpenSpec archivé)
    pr: int | None
    points_ouverts: list[str]
    suivi: str | None = None  # OpenSpec : chemin de tasks.md (les cases cochées)
    # Suivi OpenSpec, vue interne seulement (jamais dans CHAMPS_CLIENT) :
    groupes: list[dict] = field(default_factory=list)     # {"titre", "faites", "nb"} par `## ` de tasks.md
    questions: list[str] = field(default_factory=list)    # points ouverts de design.md
    capacites: list[dict] = field(default_factory=list)   # {"nom", "requirements", "scenarios"}
    validite: dict | None = None                          # {"etat": ok|ko|non vérifié, "erreur"}
    design: str | None = None                             # OpenSpec : chemin de design.md
    code: int = 0                                         # OpenSpec : cases « code fait, à vérifier » (vue interne)
    nom: str = ""                                         # OpenSpec : nom du change, sans la date d'archivage (vue interne)
    maturite: dict | None = None                          # OpenSpec : maturité du change entier (vue interne)


# Au-delà, le fichier n'est lu qu'en partie : un tasks.md énorme ne fait pas tomber la génération.
TAILLE_MAX = 1024 * 1024


def _dans_le_repo(chemin: Path, racine: Path) -> bool:
    """Vrai si le chemin, liens suivis, reste dans le repo. Un lien vers l'extérieur
    (`openspec/changes/x -> ~/autre-projet`) ferait entrer des fichiers d'ailleurs dans les pages."""
    try:
        return chemin.resolve().is_relative_to(Path(racine).resolve())
    except OSError:
        return False


def _fichier_sur(chemin: Path, racine: Path) -> bool:
    """Fichier ordinaire du repo : ni lien vers l'extérieur, ni FIFO ou périphérique (bloquants)."""
    return chemin.is_file() and _dans_le_repo(chemin, racine)


def _lire(chemin: Path) -> str:
    with open(chemin, "rb") as f:
        return f.read(TAILLE_MAX).decode("utf-8", errors="replace")


def _radical(nom: str) -> str:
    """Nom de fichier sans date, sans `-design` ni extension."""
    nom = re.sub(r"\.md$", "", nom)
    nom = re.sub(r"^\d{4}-\d{2}-\d{2}-?", "", nom)
    return re.sub(r"-design$", "", nom)


def _titre(texte: str, nom: str) -> str:
    for ligne in texte.splitlines():
        if ligne.startswith("# "):
            return ligne[2:].strip()
    return nom


def _trouver_plan(spec_rel: str, nom_spec: str, plans: dict[str, str]) -> str | None:
    for rel, texte in plans.items():
        if spec_rel in texte:
            return rel
    for rel in plans:
        if _radical(Path(rel).name) == _radical(nom_spec):
            return rel
    return None


def _cite(texte: str, nom: str) -> bool:
    """Le nom de fichier figure dans le texte comme un nom entier : `truc.md` n'est pas cité
    par `autre-truc.md`, mais l'est par `specs/truc.md` ou `(truc.md)`."""
    return re.search(rf"(?<![\w.-]){re.escape(nom)}(?![\w-])", texte) is not None


def _ledgers(racine: Path) -> list[tuple[str, str]]:
    """Couples (chemin du plan cité en première ligne, texte du ledger)."""
    resultat = []
    for chemin in sorted(racine.glob(".superpowers/sdd/*/progress.md")):
        if not _fichier_sur(chemin, racine):
            continue
        texte = _lire(chemin)
        m = re.match(r"#[^\n]*?plan:\s*(\S+)", texte)
        if m:
            resultat.append((m.group(1), texte))
    return resultat


def _ledger_du_plan(plan_rel: str, ledgers: list[tuple[str, str]]) -> str | None:
    for chemin, texte in ledgers:
        if chemin == plan_rel or chemin.endswith("/" + plan_rel):
            return texte
    return None


def _ratio(faites: int, nb: int) -> float:
    return faites / nb if nb else 0.0


def _avancement(texte_plan: str, ledger: str | None) -> tuple[int, int]:
    cases_faites = len(re.findall(r"^\s*- \[[xX]\]", texte_plan, re.M))
    cases_nb = cases_faites + len(re.findall(r"^\s*- \[ \]", texte_plan, re.M))
    mesure = (cases_faites, cases_nb)
    if ledger is not None:
        taches = len(re.findall(r"^###\s+Task\b", texte_plan, re.M))
        faites = len(set(re.findall(r"^\s*Task\s+(\d+):\s*complete", ledger, re.M | re.I)))
        if taches:
            ledger_mesure = (min(faites, taches), taches)
            if _ratio(*ledger_mesure) > _ratio(*mesure):
                mesure = ledger_mesure
    return mesure


MARQUE_CODE = re.compile(r"<!--\s*code\s*:\s*fait\s*-->", re.I)
MATURITE = re.compile(r"<!--\s*matur[ie]t[eé]?\s*:(.*?)-->", re.I)
CASE = re.compile(r"\s*- \[([ xX])\]")


def _case(ligne: str) -> str | None:
    """"verifiee", "code" (case vide avec `<!-- code: fait -->`) ou "a faire" ; None si pas une case."""
    m = CASE.match(ligne)
    if not m:
        return None
    if m.group(1) != " ":
        return "verifiee"
    return "code" if MARQUE_CODE.search(ligne) else "a faire"


def _cases(texte: str) -> tuple[int, int]:
    """(vérifiées, nb). Le code fait mais pas vérifié compte dans nb, pas dans les vérifiées."""
    etats = [e for e in map(_case, texte.splitlines()) if e]
    return etats.count("verifiee"), len(etats)


def _code_fait(texte: str) -> int:
    return sum(1 for ligne in texte.splitlines() if _case(ligne) == "code")


def _maturite(ligne: str) -> dict | None:
    """`<!-- maturite: specifie, planifie, relu 2026-10-10 -->` : mots reconnus, accents facultatifs."""
    m = MATURITE.search(ligne)
    if not m:
        return None
    corps = m.group(1).casefold()
    resultat = {"specifie": bool(re.search(r"\bsp[eé]cifi[eé]e?\b", corps)),
                "planifie": bool(re.search(r"\bplanifi[eé]e?\b", corps)),
                "relu": bool(re.search(r"\brelu(?:e|es|s)?\b", corps)), "date": ""}
    d = re.search(r"\b(\d{4}-\d{2}-\d{2})\b", corps)
    if resultat["relu"] and d:
        resultat["date"] = d.group(1)
    return resultat if any(resultat[k] for k in ("specifie", "planifie", "relu")) else None


def _maturite_change(groupes: list[dict]) -> dict | None:
    """Une étape est acquise pour le change si chaque groupe l'a ; None si aucun groupe ne déclare de maturité."""
    if not any(g["maturite"] for g in groupes):
        return None
    ms = [g["maturite"] or {} for g in groupes]
    res = {k: all(m.get(k) for m in ms) for k in ("specifie", "planifie", "relu")}
    res["date"] = max((m.get("date", "") for m in ms), default="") if res["relu"] else ""
    return res


def _groupes(texte: str) -> list[dict]:
    """Un groupe par titre `## ` de tasks.md : cases vérifiées, code fait, cases en tout, et maturité
    (commentaire juste sous le titre, lignes vides tolérées). Sans case, le groupe est omis."""
    groupes: list[dict] = []
    courant: dict | None = None
    sous_titre = False  # encore avant la première ligne de contenu du groupe
    for ligne in texte.splitlines():
        if ligne.startswith("## "):
            courant = {"titre": ligne[3:].strip()[:120], "faites": 0, "code": 0, "nb": 0, "maturite": None}
            groupes.append(courant)
            sous_titre = True
        elif courant is not None:
            if sous_titre and ligne.strip():
                courant["maturite"] = _maturite(ligne)
                sous_titre = False
            etat = _case(ligne)
            if etat:
                sous_titre = False
                courant["nb"] += 1
                courant["faites"] += etat == "verifiee"
                courant["code"] += etat == "code"
    return [g for g in groupes if g["nb"]]


TITRES_QUESTIONS = ("open questions", "questions ouvertes")
LONGUEUR_QUESTION = 200


def _nettoyer(texte: str) -> str:
    """Texte brut d'un point : sans gras, `__`, barré, backticks ni lien markdown. Le contenu d'un
    code (`<cible>___<outil>`) reste tel quel : ses underscores ne sont pas du markdown."""
    texte = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", texte)
    morceaux = texte.split("`")  # indices impairs = dans un code
    hors_code = lambda m: re.sub(r"\*\*|~~|(?<![\w_])__(?=\S)|(?<=\S)__(?![\w_])", "", m)
    texte = "".join(m if i % 2 else hors_code(m) for i, m in enumerate(morceaux))
    return re.sub(r"\s+", " ", texte).strip()


def _premiere_phrase(texte: str) -> str:
    texte = re.split(r"(?<=[.!?])\s", texte, maxsplit=1)[0]
    return texte if len(texte) <= LONGUEUR_QUESTION else texte[:LONGUEUR_QUESTION - 1].rstrip() + "…"


def _questions(texte: str) -> list[str]:
    """Points `- ` de premier niveau de la section Open Questions de design.md, sauf les barrés (réglés)."""
    items: list[list[str]] = []
    dans_section = False
    for ligne in texte.splitlines():
        if ligne.startswith("## "):
            dans_section = ligne[3:].strip().casefold() in TITRES_QUESTIONS
        elif dans_section:
            if ligne.startswith("- "):
                items.append([ligne[2:]])
            elif items and ligne[:1] in (" ", "\t") and not re.match(r"\s*- ", ligne) and ligne.strip():
                items[-1].append(ligne.strip())  # suite de l'item sur la ligne suivante
    questions = []
    for lignes in items:
        brut = " ".join(l.strip() for l in lignes)
        if brut.startswith("~~"):
            continue
        phrase = _premiere_phrase(_nettoyer(brut))
        if phrase:
            questions.append(phrase)
    return questions


def _capacites(dossier: Path, racine: Path) -> list[dict]:
    base = dossier / "specs"
    if not base.is_dir() or not _dans_le_repo(base, racine):
        return []
    resultat = []
    for cap in sorted(base.iterdir()):
        fichier = cap / "spec.md"
        if cap.is_dir() and _dans_le_repo(cap, racine) and _fichier_sur(fichier, racine):
            texte = _lire(fichier)
            resultat.append({"nom": cap.name,
                             "requirements": len(re.findall(r"^###\s+Requirement:", texte, re.M)),
                             "scenarios": len(re.findall(r"^####\s+Scenario:", texte, re.M))})
    return resultat


DELAI_VALIDATION = 20


def valider_openspec(racine: Path, nom: str) -> dict:
    """`openspec validate <nom> --strict`, stdin fermé, 20 s au plus. Sans CLI ou en cas de
    problème d'exécution : « non vérifié », jamais une exception."""
    non_verifie = {"etat": "non vérifié", "erreur": ""}
    cli = shutil.which("openspec")
    if not cli:
        return non_verifie
    try:
        r = subprocess.run([cli, "validate", nom, "--strict"], cwd=racine, stdin=subprocess.DEVNULL,
                           capture_output=True, text=True, timeout=DELAI_VALIDATION)
    except (subprocess.TimeoutExpired, OSError):
        return non_verifie
    if r.returncode == 0:
        return {"etat": "ok", "erreur": ""}
    premiere = next((l.strip() for l in f"{r.stdout}\n{r.stderr}".splitlines() if l.strip()), "")
    return {"etat": "ko", "erreur": premiere[:200]}


def _titre_openspec(texte: str, nom: str) -> str:
    titre = _titre(texte, nom)
    titre = re.sub(r"^(proposal|proposition)\s*:\s*", "", titre, flags=re.I)
    return nom if titre.strip().casefold() in TITRES_GENERIQUES else titre


def _pr_du_change(nom: str, prs: list[Any]) -> Any | None:
    """PR qui cite le dossier du change, ou dont la branche porte son nom."""
    cite = re.compile(rf"openspec/changes/(?:archive/\d{{4}}-\d{{2}}-\d{{2}}-)?{re.escape(nom)}(?![\w-])")
    branche = re.compile(rf"(?<![\w-]){re.escape(nom)}(?![\w-])")
    for pr in prs:
        if cite.search(f"{pr.titre}\n{pr.corps}") or branche.search(getattr(pr, "branche", "") or ""):
            return pr
    return None


def _changes_openspec(racine: Path, prs: list[Any],
                      valider: Callable[[Path, str], dict] | None = None) -> list[Spec]:
    base = racine / DOSSIER_OPENSPEC
    if not base.is_dir() or not _dans_le_repo(base, racine):
        return []
    dossier_sur = lambda d: d.is_dir() and _dans_le_repo(d, racine)
    dossiers = [(d, d.name, "") for d in sorted(base.iterdir()) if dossier_sur(d) and d.name != "archive"]
    archive = base / "archive"
    if dossier_sur(archive):
        for d in sorted(archive.iterdir()):
            m = re.match(r"(\d{4}-\d{2}-\d{2})-?(.*)", d.name)
            if dossier_sur(d) and m:
                dossiers.append((d, m.group(2) or d.name, m.group(1)))
    resultat = []
    for dossier, nom, date in dossiers:
        proposal = dossier / "proposal.md"
        if not _fichier_sur(proposal, racine):
            continue
        rel = lambda f: f.relative_to(racine).as_posix()
        tasks, plan = dossier / "tasks.md", dossier / "plan.md"
        tasks_sur, plan_sur = _fichier_sur(tasks, racine), _fichier_sur(plan, racine)
        faites, nb = _cases(_lire(tasks)) if tasks_sur else (0, 0)
        code = _code_fait(_lire(tasks)) if tasks_sur else 0
        if date:
            etat = "archivée"  # spec archivée, pas code livré : les suites vivent dans d'autres changes
        elif nb and faites == nb:
            etat = "livrée"
        elif faites > 0:
            etat = "en cours"
        elif nb:
            etat = "plan"
        else:
            etat = "spec"
        pr = None if date else _pr_du_change(nom, prs)
        numero = getattr(pr, "numero", getattr(pr, "number", None)) if pr else None
        design = dossier / "design.md"
        design_sur = _fichier_sur(design, racine)
        actif = not date
        groupes = _groupes(_lire(tasks)) if tasks_sur else []
        resultat.append(Spec(rel(proposal), _titre_openspec(_lire(proposal), nom),
                             date or _date_creation(dossier, racine),
                             rel(plan) if plan_sur else None, faites, nb, etat, numero, [],
                             rel(tasks) if tasks_sur else None,
                             groupes=groupes,
                             questions=_questions(_lire(design)) if actif and design_sur else [],
                             capacites=_capacites(dossier, racine),
                             validite=valider(racine, nom) if actif and valider else None,
                             design=rel(design) if design_sur else None, code=code,
                             nom=nom, maturite=_maturite_change(groupes)))
    return resultat


def _date_creation(dossier: Path, racine: Path) -> str:
    """Champ `created` de `.openspec.yaml` (AAAA-MM-JJ), ou "" : la ligne du change n'affiche alors aucune date."""
    meta = dossier / ".openspec.yaml"
    if not _fichier_sur(meta, racine):
        return ""
    m = re.search(r"""^created:\s*["']?(\d{4}-\d{2}-\d{2})["']?\s*$""", _lire(meta), re.M)
    return m.group(1) if m else ""


# Section « Spec OpenSpec » de la vue interne : textes markdown bruts, rendus dans la page.
MD_PAR_FICHIER = 1024 * 1024
MD_PLAFOND = 5 * 1024 * 1024


def _fichiers_md(racine: Path) -> list[tuple[Path, str]]:
    """(fichier, change) dans l'ordre d'affichage : pour chaque change actif, proposal, design,
    specs/<capacité>/spec.md, tasks, plan ; puis les specs en vigueur de openspec/specs/."""
    sur_dossier = lambda d: d.is_dir() and _dans_le_repo(d, racine)

    def capacites(base: Path) -> list[Path]:
        return [c / "spec.md" for c in sorted(base.iterdir()) if sur_dossier(c)] if sur_dossier(base) else []

    liste: list[tuple[Path, str]] = []
    base = racine / DOSSIER_OPENSPEC
    if sur_dossier(base):
        for d in sorted(base.iterdir()):
            if d.name == "archive" or not sur_dossier(d) or not _fichier_sur(d / "proposal.md", racine):
                continue
            fichiers = [d / "proposal.md", d / "design.md", *capacites(d / "specs"), d / "tasks.md", d / "plan.md"]
            liste += [(f, d.name) for f in fichiers]
    liste += [(f, "") for f in capacites(racine / "openspec" / "specs")]
    return [(f, change) for f, change in liste if _fichier_sur(f, racine)]


def lire_markdown_openspec(racine: Path) -> list[dict]:
    """Texte brut de chaque fichier, pour la vue interne seulement (jamais dans CHAMPS_CLIENT).
    1 Mo par fichier, 5 Mo en tout ; au-delà, `tronque` est vrai (texte coupé, ou vide)."""
    racine = Path(racine)
    reste = MD_PLAFOND
    resultat = []
    for f, change in _fichiers_md(racine):
        taille = f.stat().st_size
        limite = min(MD_PAR_FICHIER, reste)
        with open(f, "rb") as flux:
            brut = flux.read(limite) if limite > 0 else b""
        reste -= len(brut)
        # final=False : un caractère coupé par le plafond est laissé de côté, pas remplacé par « � ».
        texte = codecs.getincrementaldecoder("utf-8")(errors="replace").decode(brut, final=len(brut) >= taille)
        resultat.append({"chemin": f.relative_to(racine).as_posix(), "change": change, "taille": taille,
                         "texte": texte, "tronque": len(brut) < taille})
    return resultat


TITRE_POINTS_OUVERTS = re.compile(r"^(#{1,6})\s+.*\b(questions? ouvertes?|points? ouverts?|open questions?)\b",
                                  re.I)


def _sections_points_ouverts(texte: str) -> tuple[list[str], str]:
    """(cases vides des sections « Questions ouvertes » ou « Points ouverts », texte sans ces sections).
    Une section va jusqu'au titre suivant de même niveau ou plus haut."""
    points, reste, niveau = [], [], None
    for ligne in texte.splitlines():
        titre = re.match(r"^(#{1,6})\s", ligne)
        if titre and niveau is not None and len(titre.group(1)) <= niveau:
            niveau = None
        if titre and niveau is None and (m := TITRE_POINTS_OUVERTS.match(ligne)):
            niveau = len(m.group(1))
            continue
        if niveau is None:
            reste.append(ligne)
        elif _case(ligne) in ("a faire", "code"):
            points.append(_nettoyer(CASE.sub("", ligne, count=1)))
    return [p for p in points if p], "\n".join(reste)


def plans_manquants(racine: Path, declares: Iterable[dict]) -> list[str]:
    """Fichiers déclarés dans la clé `plans` du yaml qui n'existent pas (ou sortent du repo)."""
    manquants = []
    for d in declares:
        for chemin in (d["spec"], d.get("plan")):
            if chemin and not _fichier_sur(racine / chemin, racine):
                manquants.append(chemin)
    return manquants


def _specs_declarees(racine: Path, declares: Iterable[dict], prs: list[Any], deja: set[str]) -> list[Spec]:
    """Specs de la clé `plans` : avancement par les cases du plan, points ouverts par les sections
    « Questions ouvertes » de la spec et du plan (leurs cases ne comptent pas dans l'avancement).
    Une PR qui cite le fichier est liée, sans marquer la spec livrée : une spec de projet
    (`docs/SPEC.md`) vit longtemps et beaucoup de PR la citent."""
    specs = []
    for d in declares:
        spec_rel, plan_rel = d["spec"], d.get("plan")
        if spec_rel in deja or not _fichier_sur(racine / spec_rel, racine):
            continue
        texte_spec = _lire(racine / spec_rel)
        points, _ = _sections_points_ouverts(texte_spec)
        faites = nb = 0
        if plan_rel and _fichier_sur(racine / plan_rel, racine):
            points_plan, texte_plan = _sections_points_ouverts(_lire(racine / plan_rel))
            points += points_plan
            faites, nb = _avancement(texte_plan, None)
        else:
            plan_rel = None
        noms = [Path(spec_rel).name] + ([Path(plan_rel).name] if plan_rel else [])
        pr_liee = next((pr for pr in prs if any(_cite(f"{pr.titre}\n{pr.corps}", n) for n in noms)), None)
        if nb > 0 and faites == nb:
            etat = "livrée"
        elif faites > 0:
            etat = "en cours"
        elif plan_rel:
            etat = "plan"
        else:
            etat = "spec"
        numero = getattr(pr_liee, "numero", getattr(pr_liee, "number", None)) if pr_liee else None
        m = re.match(r"\d{4}-\d{2}-\d{2}", Path(spec_rel).name)
        specs.append(Spec(spec_rel, _titre(texte_spec, Path(spec_rel).name), m.group(0) if m else "",
                          plan_rel, faites, nb, etat, numero, points))
    return specs


def lire_specs(racine: Path, prs_mergees: Iterable[Any], prs_ouvertes: Iterable[Any] = (),
               valider: Callable[[Path, str], dict] | None = None,
               declares: Iterable[dict] = ()) -> list[Spec]:
    prs = list(prs_mergees)
    ouvertes = list(prs_ouvertes)
    plans = {p.relative_to(racine).as_posix(): _lire(p)
             for p in sorted((racine / DOSSIER_PLANS).glob("*.md")) if _fichier_sur(p, racine)}
    ledgers = _ledgers(racine)
    specs = []
    for chemin in sorted((racine / DOSSIER_SPECS).glob("*.md")):
        if not _fichier_sur(chemin, racine):
            continue
        nom = chemin.name
        spec_rel = chemin.relative_to(racine).as_posix()
        m = re.match(r"\d{4}-\d{2}-\d{2}", nom)
        plan_rel = _trouver_plan(spec_rel, nom, plans)
        faites = nb = 0
        points: list[str] = []
        if plan_rel:
            ledger = _ledger_du_plan(plan_rel, ledgers)
            faites, nb = _avancement(plans[plan_rel], ledger)
            if ledger:
                points = [l.split("Ruling:", 1)[1].strip() for l in ledger.splitlines() if "Ruling:" in l]
        noms = [nom] + ([Path(plan_rel).name] if plan_rel else [])
        pr_liee = next((pr for pr in prs
                        if any(_cite(f"{pr.titre}\n{pr.corps}", n) for n in noms)), None)
        if (nb > 0 and faites == nb) or pr_liee:
            etat = "livrée"
        elif faites > 0:
            etat = "en cours"
        elif plan_rel:
            etat = "plan"
        else:
            etat = "spec"
        numero = getattr(pr_liee, "numero", getattr(pr_liee, "number", None)) if pr_liee else None
        specs.append(Spec(spec_rel, _titre(_lire(chemin), nom), m.group(0) if m else "",
                          plan_rel, faites, nb, etat, numero, points))
    specs += _specs_declarees(racine, declares, prs, {s.fichier for s in specs})
    return specs + _changes_openspec(racine, ouvertes + prs, valider)
