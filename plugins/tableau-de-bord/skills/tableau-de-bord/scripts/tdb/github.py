"""Lecture des pull requests et de leur CI via la CLI gh (optionnel)."""
import json
import os
import subprocess
from dataclasses import dataclass
from pathlib import Path

DELAI = 30  # secondes : un gh qui ne répond pas ne doit pas figer le hook git
CHAMPS = "number,title,body,state,mergedAt,createdAt,url,headRefName,statusCheckRollup"


@dataclass
class PR:
    numero: int
    titre: str
    corps: str
    etat: str
    date: str
    url: str
    ci: str | None
    branche: str


def _ci(controles: list[dict] | None) -> str | None:
    """Résume statusCheckRollup : échec prime sur en cours, qui prime sur ok."""
    if not controles:
        return None
    echec = en_cours = False
    for c in controles:
        if "state" in c:  # StatusContext
            etat = c["state"].upper()
            echec |= etat in ("FAILURE", "ERROR")
            en_cours |= etat in ("PENDING", "EXPECTED")
        elif (c.get("status") or "").upper() != "COMPLETED":  # CheckRun
            en_cours = True
        else:
            echec |= (c.get("conclusion") or "").upper() in (
                "FAILURE", "TIMED_OUT", "CANCELLED", "STARTUP_FAILURE", "ACTION_REQUIRED")
    return "échec" if echec else "en cours" if en_cours else "ok"


def _pr(brut: dict) -> PR:
    etat = (brut.get("state") or "").lower()
    quand = (brut.get("mergedAt") if etat == "merged" else None) or brut.get("createdAt") or ""
    return PR(brut["number"], brut.get("title") or "", brut.get("body") or "", etat, quand[:10],
              brut.get("url") or "", _ci(brut.get("statusCheckRollup")),
              brut.get("headRefName") or "")


def lire_prs(racine: Path, compte_gh: str | None,
             executer=subprocess.run) -> tuple[list[PR], str | None]:
    env = None
    try:
        if compte_gh:
            jeton = executer(["gh", "auth", "token", "--user", compte_gh], cwd=racine,
                             capture_output=True, text=True, timeout=DELAI)
            if jeton.returncode != 0 or not jeton.stdout.strip():
                return [], f"PR non lues : compte gh {compte_gh} indisponible"
            env = {**os.environ, "GH_TOKEN": jeton.stdout.strip()}
        res = executer(["gh", "pr", "list", "--state", "all", "--limit", "200", "--json", CHAMPS],
                       cwd=racine, capture_output=True, text=True, env=env, timeout=DELAI)
    except subprocess.TimeoutExpired:
        return [], "PR non lues : gh ne répond pas"
    except FileNotFoundError:
        return [], "PR non lues : gh absent"
    except OSError as e:
        return [], f"PR non lues : {e.strerror or 'gh inutilisable'}"
    if res.returncode != 0:
        lignes = (res.stderr or "").strip().splitlines()
        return [], f"PR non lues : {lignes[0] if lignes else 'gh a échoué'}"
    try:
        return [_pr(b) for b in json.loads(res.stdout)], None
    except (ValueError, KeyError, TypeError, AttributeError):
        return [], "PR non lues : sortie de gh illisible"
