#!/usr/bin/env bash
# Range la cle OpenAI dans le Trousseau macOS, sans qu'elle passe par l'ecran,
# l'historique du shell, ni un fichier en clair.
#
# `security ... -w` sans valeur DEMANDE la cle en saisie masquee: c'est tout l'interet.
# La passer en argument la mettrait dans l'historique du shell et dans `ps`.
set -euo pipefail

SERVICE="OPENAI_API_KEY"
ACCOUNT="${USER}"

if security find-generic-password -a "$ACCOUNT" -s "$SERVICE" >/dev/null 2>&1; then
  echo "Une cle existe deja dans le Trousseau pour $SERVICE."
  read -r -p "La remplacer ? [o/N] " reponse
  [[ "$reponse" =~ ^[oO]$ ]] || { echo "Rien n'a ete change."; exit 0; }
  security add-generic-password -U -a "$ACCOUNT" -s "$SERVICE" -w
else
  echo "Collez la cle quand elle est demandee. Elle ne s'affichera pas."
  security add-generic-password -a "$ACCOUNT" -s "$SERVICE" -w
fi

LIGNE='export OPENAI_API_KEY=$(security find-generic-password -a "$USER" -s OPENAI_API_KEY -w 2>/dev/null)'
if ! grep -qF 'security find-generic-password -a "$USER" -s OPENAI_API_KEY' "$HOME/.zshrc" 2>/dev/null; then
  printf '\n# Cle OpenAI, lue depuis le Trousseau (skill infographie)\n%s\n' "$LIGNE" >> "$HOME/.zshrc"
  echo "Ligne ajoutee a ~/.zshrc."
else
  echo "~/.zshrc lit deja la cle depuis le Trousseau, rien a ajouter."
fi

echo
echo "Ouvrez un nouveau terminal, puis verifiez SANS afficher la cle :"
echo '  [ -n "$OPENAI_API_KEY" ] && echo "cle chargee (${#OPENAI_API_KEY} caracteres)"'
