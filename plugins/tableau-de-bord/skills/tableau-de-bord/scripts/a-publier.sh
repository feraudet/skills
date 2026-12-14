#!/usr/bin/env bash
# Usage : a-publier.sh [--marquer] <interne|client|live>
# Sans --marquer : code 0 si la page a changé depuis sa dernière publication, 1 sinon.
# Avec --marquer : note que la page vient d'être publiée.
# À lancer depuis le projet. TDB_SORTIE remplace le dossier .claude/tableau-de-bord/.
set -u
scripts="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [ -n "${TDB_SORTIE:-}" ]; then
  dossier="$TDB_SORTIE"
else
  racine="$(git rev-parse --show-toplevel 2>/dev/null)" || { echo "a-publier.sh : pas dans un repo git" >&2; exit 2; }
  dossier="$racine/.claude/tableau-de-bord"
fi
PYTHONPATH="$scripts${PYTHONPATH:+:$PYTHONPATH}" exec python3 -m tdb.empreinte "$@" "$dossier"
