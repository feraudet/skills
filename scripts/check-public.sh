#!/usr/bin/env bash
# Contrôle avant publication : secrets (gitleaks) et données personnelles génériques.
# Usage : scripts/check-public.sh [motifs-privés.txt]
# Le fichier de motifs privés est optionnel et reste hors du repo.
set -euo pipefail
cd "$(dirname "$0")/.."

status=0
# docs/superpowers and .superpowers hold private working notes, ignored by git and never published.
excludes=(--exclude-dir=node_modules --exclude-dir=.git --exclude-dir=.next --exclude-dir=out --exclude-dir=.source --exclude-dir=superpowers --exclude-dir=.superpowers --exclude=check-public.sh)
public=(plugins README.md README.fr.md .claude-plugin scripts site/content site/public site/lib site/app site/components .github)

if command -v gitleaks >/dev/null 2>&1; then
  gitleaks dir --no-banner --redact --config .gitleaks.toml . || status=1
else
  echo "gitleaks absent : contrôle des secrets sauté" >&2
fi

# Motifs génériques : adresses mail, IP privées, chemins de home, tokens courants
generic='[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}|\b(192\.168|10\.[0-9]+|172\.(1[6-9]|2[0-9]|3[01]))\.[0-9]+\.[0-9]+\b|/Users/[a-z]|/home/[a-z]|gh[pousr]_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9-]{20,}|AKIA[0-9A-Z]{16}'
# Faux positifs admis : adresses d'exemple, URL git de test (o/r), noreply
allow='components/home/|noreply@anthropic\.com|users\.noreply\.github\.com|@example\.(com|org)|git@github\.com:(22/)?(o/r|owner/repo)|ghp_secret@github\.com'

hits=$(grep -rInE "${excludes[@]}" "$generic" "${public[@]}" 2>/dev/null | grep -vE "$allow" || true)
if [ -n "$hits" ]; then
  echo "Données personnelles possibles :"; echo "$hits"; status=1
fi

if [ "${1:-}" != "" ] && [ -f "$1" ]; then
  pattern=$(grep -vE '^\s*(#|$)' "$1" | paste -sd'|' -)
  hits=$(grep -rInEi "${excludes[@]}" "$pattern" . || true)
  if [ -n "$hits" ]; then
    echo "Motifs privés trouvés :"; echo "$hits"; status=1
  fi
fi

# Tirets cadratin et demi-cadratin
hits=$(grep -rInP "${excludes[@]}" '[\x{2013}\x{2014}]' "${public[@]}" 2>/dev/null || true)
if [ -n "$hits" ]; then
  echo "Tirets longs :"; echo "$hits"; status=1
fi

[ $status -eq 0 ] && echo "Contrôle OK"
exit $status
