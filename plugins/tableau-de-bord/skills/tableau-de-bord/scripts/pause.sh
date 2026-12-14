#!/bin/sh
# tableau-de-bord : met en pause ou relance le tableau de bord du repo courant (/tdb).
# En pause, le hook de fin de tour ne demande plus de republier, et Claude ne met plus
# l'URL du tableau de bord en fin de réponse. Le marqueur .pause est ignoré par git (il est
# ajouté au .gitignore du dossier s'il n'y est pas) : la pause est propre à ce poste.
#   pause.sh          bascule et affiche le nouvel état
#   pause.sh etat     affiche l'état sans le changer
#   pause.sh on|off   met en pause ou relance
racine="$(git rev-parse --show-toplevel 2>/dev/null)" || { echo "hors d'un repo git" >&2; exit 2; }
sortie="${TDB_SORTIE:-$racine/.claude/tableau-de-bord}"
marqueur="$sortie/.pause"

mettre_en_pause() {
  mkdir -p "$sortie" && : >"$marqueur"
  # Projet installé avant l'arrivée de la pause : son .gitignore ne connaît pas .pause.
  if ! grep -qx '\.pause' "$sortie/.gitignore" 2>/dev/null; then
    echo ".pause" >>"$sortie/.gitignore"
  fi
}

case "${1:-bascule}" in
  etat) ;;
  on) mettre_en_pause ;;
  off) rm -f "$marqueur" ;;
  bascule) if [ -f "$marqueur" ]; then rm -f "$marqueur"; else mettre_en_pause; fi ;;
  *) echo "usage : pause.sh [etat|on|off]" >&2; exit 2 ;;
esac
if [ -f "$marqueur" ]; then echo "en pause"; else echo "actif"; fi
