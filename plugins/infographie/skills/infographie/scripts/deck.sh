#!/usr/bin/env bash
# Genere un jeu de slides coherentes: une charte partagee, un fichier de contenu par slide.
#
# Le patron vient de l'usage reel: une charte recopiee a l'identique dans chaque prompt est
# ce qui fait que cinq slides se ressemblent. La tenir dans UN fichier evite qu'elle derive
# d'une slide a l'autre, et evite surtout qu'une correction n'en corrige qu'une sur cinq.
#
#   <dir>/_charte.txt        la charte, recopiee telle quelle a la fin de chaque prompt
#   <dir>/01-contexte.txt    le contenu de la slide 1, libelles ecrits mot pour mot
#   <dir>/02-...txt          etc, l'ordre des noms est l'ordre des slides
#
# Le prompt reellement envoye (contenu + charte) est garde a cote du PNG: sans lui, une
# image ne se reproduit ni ne se corrige.
set -euo pipefail

usage() {
    cat >&2 <<'USAGE'
usage: deck.sh <dir-prompts> <dir-sortie> [--charte NOM] [--size WxH] [--jobs N]
               [--dry-run] [-- ARGS...]

  --charte   nom d'une charte de chartes/ (ou un chemin). Par defaut <dir>/_charte.txt
  --size     defaut 1376x768, le 16:9 le plus large que MAI accepte
  --jobs     appels simultanes, defaut 5
  --dry-run  montre ce qui serait lance, sans appeler l'API
  --list     liste les chartes disponibles et sort
  --         tout ce qui suit part tel quel a openai-image.py (ex: --backend openai)
USAGE
    exit 2
}

RACINE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

lister_chartes() {
    for c in "$RACINE"/chartes/*.txt; do
        [ -e "$c" ] || continue
        printf '  %-16s %s\n' "$(basename "$c" .txt)" "$(head -1 "$c" | cut -c1-58)"
    done
}

if [ "${1:-}" = "--list" ]; then
    echo "chartes disponibles dans $RACINE/chartes :" >&2
    lister_chartes >&2
    exit 0
fi

[ $# -ge 2 ] || usage
SRC=$1; OUT=$2; shift 2
SIZE=1376x768; JOBS=5; DRY=0; CHARTE_NOM=""; EXTRA=()
while [ $# -gt 0 ]; do
    case $1 in
        --charte) CHARTE_NOM=${2:?}; shift 2 ;;
        --size) SIZE=${2:?}; shift 2 ;;
        --jobs) JOBS=${2:?}; shift 2 ;;
        --dry-run) DRY=1; shift ;;
        --) shift; EXTRA=("$@"); break ;;
        *) usage ;;
    esac
done

# Une charte nommee l'emporte sur le _charte.txt local: c'est ce qui permet de rejouer le
# meme contenu dans une autre charte sans toucher aux fichiers de slides.
if [ -n "$CHARTE_NOM" ]; then
    if [ -f "$CHARTE_NOM" ]; then CHARTE="$CHARTE_NOM"
    elif [ -f "$RACINE/chartes/$CHARTE_NOM.txt" ]; then CHARTE="$RACINE/chartes/$CHARTE_NOM.txt"
    else
        echo "charte inconnue: $CHARTE_NOM" >&2
        echo "chartes disponibles :" >&2; lister_chartes >&2
        exit 1
    fi
else
    CHARTE="$SRC/_charte.txt"
fi
[ -f "$CHARTE" ] || {
    echo "aucune charte: ni --charte, ni $SRC/_charte.txt" >&2
    echo "chartes disponibles :" >&2; lister_chartes >&2
    exit 1
}

# Les fichiers de contenu: tout sauf la charte et les prompts assembles d'un run precedent.
mapfile -t SLIDES < <(find "$SRC" -maxdepth 1 -name '*.txt' ! -name '_*' ! -name '*-full.txt' | sort)
[ ${#SLIDES[@]} -gt 0 ] || { echo "aucun fichier de contenu dans $SRC" >&2; exit 1; }

GEN="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/openai-image.py"
mkdir -p "$OUT"
echo "${#SLIDES[@]} slides, charte $(basename "$CHARTE" .txt), $SIZE, $JOBS en parallele" >&2

STATUS=$(mktemp -d); trap 'rm -rf "$STATUS"' EXIT
for f in "${SLIDES[@]}"; do
    nom=$(basename "$f" .txt)
    prompt="$OUT/$nom-full.txt"
    cat "$f" "$CHARTE" > "$prompt"
    if [ "$DRY" = 1 ]; then
        echo "[dry-run] $nom -> $OUT/$nom.png  ($(wc -c < "$prompt") octets de prompt)"
        continue
    fi
    # Un echec ne doit pas emporter les autres slides: chaque appel note son code a part.
    (
        if "$GEN" generate --prompt-file "$prompt" --out "$OUT/$nom.png" --size "$SIZE" \
             "${EXTRA[@]+"${EXTRA[@]}"}" >/dev/null 2>"$STATUS/$nom.err"; then
            echo ok > "$STATUS/$nom.code"
        else
            echo ko > "$STATUS/$nom.code"
        fi
    ) &
    while [ "$(jobs -rp | wc -l)" -ge "$JOBS" ]; do wait -n; done
done
wait
[ "$DRY" = 1 ] && exit 0

echec=0
for f in "${SLIDES[@]}"; do
    nom=$(basename "$f" .txt)
    if [ "$(cat "$STATUS/$nom.code" 2>/dev/null)" = ok ]; then
        echo "  OK   $OUT/$nom.png"
    else
        echec=1
        echo "  ECHEC $nom: $(tail -2 "$STATUS/$nom.err" 2>/dev/null | tr '\n' ' ')" >&2
    fi
done
echo "prompts assembles conserves dans $OUT/*-full.txt" >&2
exit $echec
