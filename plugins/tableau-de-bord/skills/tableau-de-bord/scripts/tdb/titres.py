"""Titres lisibles des Artifacts, trouvés dans le repo, sans appel réseau.

Ordre de priorité, pour chaque URL :

1. `titres_artifacts` du yaml (titre imposé) ;
2. un fichier YAML qui cite l'URL en valeur d'une clé : `title`/`titre`, sinon `fr.title`,
   `en.title`, le premier `*.title`, sinon `nom`/`name` ;
3. le texte d'un lien Markdown `[texte](url)` ou HTML `<a href="url">texte</a>` ;
4. le `title` du frontmatter d'un fichier Markdown qui cite l'URL en valeur d'une clé ;
5. à défaut, « Artifact » suivi des 6 premiers caractères de l'identifiant.

Un titre est un texte libre écrit dans le repo : il passe par le contrôle des fuites de la vue
client comme toute autre chaîne (`controler_vue`).
"""
import html
import re
from pathlib import Path

import yaml

from tdb.specs import _fichier_sur, _lire

TITRE_MAX = 120
# Le yaml du tableau de bord cite les URL de ses propres pages : il n'est jamais une source.
CONFIG_TDB = ".claude/tableau-de-bord.yaml"
EXT_YAML = (".yaml", ".yml")
EXT_MARKDOWN = (".md", ".mdx", ".markdown")
# Textes de lien qui ne disent rien de l'Artifact.
MOTS_VIDES = {"lien", "le lien", "ce lien", "link", "this link", "the link", "ici", "here", "voir",
              "see", "clic", "cliquer ici", "cliquez ici", "click here", "artifact", "url", "page"}

_BALISE = re.compile(r"<[^>]*>")
_FRONTMATTER = re.compile(r"\A---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|\Z)", re.DOTALL)


def _ident(url: str) -> str:
    return url.strip().rstrip("/").rsplit("/", 1)[-1]


def titre_par_defaut(url: str) -> str:
    return f"Artifact {_ident(url)[:6]}…"


def nettoyer(texte) -> str:
    """Sans HTML, espaces normalisés, `TITRE_MAX` caractères au plus. Chaîne vide si rien ne reste."""
    if not isinstance(texte, str):
        return ""
    texte = _BALISE.sub(" ", html.unescape(_BALISE.sub(" ", texte)))
    texte = " ".join(texte.split())
    if len(texte) > TITRE_MAX:
        texte = texte[:TITRE_MAX - 1].rstrip() + "…"
    return texte


def _utile(texte: str, url: str) -> bool:
    """Un texte de lien compte s'il n'est ni l'URL, ni une autre URL, ni un mot vide."""
    t = texte.strip().casefold()
    if not t or t.startswith(("http://", "https://")) or _ident(url).casefold() in t:
        return False
    return t.strip(" .:!?»«\"'()[]") not in MOTS_VIDES


def _cite(valeur, ident: str) -> bool:
    """Vrai si une valeur (à n'importe quelle profondeur) est l'URL de l'Artifact."""
    if isinstance(valeur, str):
        v = valeur.strip().rstrip("/")
        return v.startswith(("https://", "http://")) and v.rsplit("/", 1)[-1] == ident
    if isinstance(valeur, dict):
        return any(_cite(v, ident) for v in valeur.values())
    if isinstance(valeur, list):
        return any(_cite(v, ident) for v in valeur)
    return False


def _titre_yaml(donnees: dict) -> str:
    for cle in ("title", "titre"):
        if t := nettoyer(donnees.get(cle)):
            return t
    sous = [donnees.get("fr"), donnees.get("en")] + list(donnees.values())
    for v in sous:
        if isinstance(v, dict) and (t := nettoyer(v.get("title"))):
            return t
    for cle in ("nom", "name"):
        if t := nettoyer(donnees.get(cle)):
            return t
    return ""


def _charger_yaml(texte: str):
    """`safe_load` qui ne fait jamais tomber la génération : un yaml malformé vaut rien."""
    try:
        return yaml.safe_load(texte)
    except Exception:  # YAMLError, mais aussi RecursionError sur un yaml piégé
        return None


def _liens(texte: str, url: str) -> list[str]:
    u = re.escape(url.strip().rstrip("/")) + r"/?"
    md = re.compile(r"\[([^\]\n]{1,500})\]\(\s*<?" + u + r">?(?:\s+\"[^\"]*\")?\s*\)")
    a = re.compile(r"<a\s[^>]*?href\s*=\s*[\"']" + u + r"[\"'][^>]*>(.{1,1000}?)</a\s*>",
                   re.IGNORECASE | re.DOTALL)
    return [m.group(1) for m in md.finditer(texte)] + [m.group(1) for m in a.finditer(texte)]


def trouver_titres(racine: Path, mentions: dict[str, list[str]],
                   imposes: dict[str, str] | None = None) -> dict[str, tuple[str, str]]:
    """`{url: (titre, source)}` pour chaque URL de `mentions` (`{url: [fichiers qui la citent]}`).

    Chaque fichier n'est lu qu'une fois, avec les limites des specs : fichier ordinaire du repo,
    premier Mo seulement. La source dit d'où vient le titre (`titres_artifacts`, `yaml:<chemin>`,
    `lien:<chemin>`, `frontmatter:<chemin>` ou `défaut`).
    """
    racine = Path(racine)
    imposes = {_ident(u): t for u, t in (imposes or {}).items()}
    textes: dict[str, str | None] = {}
    yamls: dict[str, object] = {}

    def texte(chemin: str) -> str | None:
        if chemin not in textes:
            f = racine / chemin
            textes[chemin] = _lire(f) if _fichier_sur(f, racine) else None
        return textes[chemin]

    def donnees(chemin: str, brut: str):
        if chemin not in yamls:
            yamls[chemin] = _charger_yaml(brut)
        return yamls[chemin]

    resultat: dict[str, tuple[str, str]] = {}
    for url, fichiers in mentions.items():
        ident = _ident(url)
        if t := nettoyer(imposes.get(ident)):
            resultat[url] = (t, "titres_artifacts")
            continue
        fichiers = sorted(set(f for f in fichiers if f != CONFIG_TDB))
        trouve = None
        # Rang 2 : yaml qui cite l'URL.
        for f in fichiers:
            if f.lower().endswith(EXT_YAML) and (brut := texte(f)) is not None:
                d = donnees(f, brut)
                if isinstance(d, dict) and _cite(d, ident) and (t := _titre_yaml(d)):
                    trouve = (t, f"yaml:{f}")
                    break
        # Rang 3 : texte d'un lien.
        if not trouve:
            for f in fichiers:
                if (brut := texte(f)) is None:
                    continue
                t = next((n for n in map(nettoyer, _liens(brut, url)) if n and _utile(n, url)), "")
                if t:
                    trouve = (t, f"lien:{f}")
                    break
        # Rang 4 : frontmatter Markdown.
        if not trouve:
            for f in fichiers:
                if not f.lower().endswith(EXT_MARKDOWN) or (brut := texte(f)) is None:
                    continue
                m = _FRONTMATTER.match(brut)
                d = _charger_yaml(m.group(1)) if m else None
                if isinstance(d, dict) and _cite(d, ident) and (t := nettoyer(d.get("title"))):
                    trouve = (t, f"frontmatter:{f}")
                    break
        resultat[url] = trouve or (titre_par_defaut(url), "défaut")
    return resultat
