"""Documents du projet : docs du repo, Artifacts, livrables, captures et rapports."""
import re
import subprocess
from dataclasses import dataclass
from datetime import date as _date
from pathlib import Path

from tdb.config import Config
from tdb.fil import lire_journal
from tdb.github import PR
from tdb.titres import trouver_titres

# Motif compatible avec `git grep -E` ; `_artifact_reel` écarte ensuite les exemples (`XXXX`).
URL_ARTIFACT = re.compile(r"https://claude\.ai/artifact/[A-Za-z0-9]{16,}")
EXTENSIONS_DOCS = (".md", ".pdf", ".png", ".svg")


@dataclass
class Document:
    famille: str  # "doc", "artifact", "livrable" ou "capture"
    titre: str
    chemin: str | None
    url: str | None
    date: str
    public: bool


def _artifact_reel(url: str) -> bool:
    """Un vrai id d'Artifact mêle majuscules et minuscules (`MQZRfWLTbGyNhKPVcDsiwa`)."""
    ident = url.rsplit("/", 1)[1]
    return any(c.isupper() for c in ident) and any(c.islower() for c in ident)


def _ident(url: str) -> str:
    """Identifiant d'un Artifact : dernier segment de l'URL, sans `/` final."""
    return url.strip().rstrip("/").rsplit("/", 1)[-1]


def _git(racine: Path, *args: str, ok: bool = False) -> str:
    res = subprocess.run(["git", "-c", "core.quotepath=false", *args], cwd=racine, capture_output=True,
                         text=True, encoding="utf-8")
    if res.returncode != 0 and not ok:
        res.check_returncode()
    return res.stdout if res.returncode == 0 else ""


def _date_fichier(racine: Path, chemin: str) -> str:
    sortie = _git(racine, "log", "-1", "--date=short", "--format=%ad", "--", chemin, ok=True).strip()
    if sortie:
        return sortie
    try:
        return _date.fromtimestamp((racine / chemin).stat().st_mtime).isoformat()
    except OSError:
        return ""


def _date_premiere_mention(racine: Path, url: str) -> str:
    lignes = _git(racine, "log", "-S", url, "--date=short", "--format=%ad", ok=True).split()
    return lignes[-1] if lignes else ""


def _glob(motif: str) -> re.Pattern:
    """Glob : `*` ne traverse pas `/`, `**` traverse les dossiers."""
    morceaux = re.split(r"(\*\*|\*|\?)", motif)
    regex = "".join(".*" if m == "**" else "[^/]*" if m == "*" else "[^/]" if m == "?" else re.escape(m)
                    for m in morceaux)
    return re.compile(regex + r"\Z", re.DOTALL)


def _public(valeur: str | None, motifs: list[str]) -> bool:
    return bool(valeur) and any(_glob(m).match(valeur) for m in motifs)


def _fichiers(racine: Path) -> list[str]:
    """Fichiers suivis par git. Les captures Playwright (`.playwright-mcp/`) sont des traces de
    session, pas des documents du projet : elles ne sont plus listées (2026-10-12)."""
    return sorted(f for f in _git(racine, "ls-files").split("\n")
                  if f and not f.startswith(".playwright-mcp/"))


def lire_documents(racine: Path, config: Config, prs: list[PR]) -> list[Document]:
    racine = Path(racine)
    docs: list[Document] = []
    vus: set[str] = set()

    def ajouter(famille, titre, chemin, url, date):
        docs.append(Document(famille, titre, chemin, url, date,
                             _public(chemin, config.documents_publics) or _public(url, config.documents_publics)))

    for f in _fichiers(racine):
        nom = Path(f).name
        if (f.startswith("docs/") and f.endswith(EXTENSIONS_DOCS)
                and not f.startswith("docs/superpowers/")):
            ajouter("doc", nom, f, None, _date_fichier(racine, f))
        elif nom.startswith("rapport") and nom.endswith(".md"):
            ajouter("capture", nom, f, None, _date_fichier(racine, f))

    # Artifacts : mentions dans les fichiers suivis, le journal et les PR.
    # Une seule passe `git grep` : les URL et, pour chacune, les fichiers qui la citent (titres).
    urls: list[tuple[str, str]] = []
    mentions: dict[str, list[str]] = {}
    for ligne in _git(racine, "grep", "-z", "-n", "-o", "-I", "-E", URL_ARTIFACT.pattern,
                      ok=True).split("\n"):
        champs = ligne.split("\0")
        if len(champs) != 3:
            continue
        fichier, _, u = champs
        urls.append((u, ""))
        mentions.setdefault(u, []).append(fichier)
    for entree in lire_journal(racine):
        for u in URL_ARTIFACT.findall(" ".join(str(v) for v in entree.values())):
            urls.append((u, entree.get("date", "")))
    for p in prs:
        for u in URL_ARTIFACT.findall(p.corps):
            urls.append((u, p.date))
    # Les deux pages du tableau de bord ne sont pas des documents du projet : la vue interne
    # ne doit jamais atteindre la vue client.
    propres = {_ident(u) for u in (config.url_interne, config.url_client) if u}
    retenues: list[tuple[str, str]] = []
    for u, d in urls:
        if u in vus or not _artifact_reel(u) or _ident(u) in propres:
            continue
        vus.add(u)
        retenues.append((u, d))
    titres = trouver_titres(racine, {u: mentions.get(u, []) for u, _ in retenues}, config.titres_artifacts)
    for u, d in retenues:
        ajouter("artifact", titres[u][0], None, u, _date_premiere_mention(racine, u) or d)

    # Livrables : tags de release puis déploiements déclarés.
    for ligne in _git(racine, "for-each-ref", "refs/tags", "--format=%(refname:short)\t%(creatordate:short)",
                      ok=True).splitlines():
        tag, _, d = ligne.partition("\t")
        ajouter("livrable", tag, None, None, d)
    tete = _git(racine, "log", "-1", "--date=short", "--format=%ad", ok=True).strip()
    for dep in config.deploiements:
        est_url = dep.startswith("http")
        ajouter("livrable", dep, None if est_url else dep, dep if est_url else None, tete)

    return docs
