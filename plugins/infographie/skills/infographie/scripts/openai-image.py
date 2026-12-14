#!/usr/bin/env python3
"""Génère et retouche des images via OpenAI ou Azure MAI, sans dépendance externe.

Pourquoi un script plutôt que du `curl` à la main : la génération rend du base64, pas une
URL, donc chaque appel demande un décodage. Et la retouche est du multipart avec un champ
répété (`image[]`), que personne n'écrit correctement à la main deux fois de suite.

Deux moteurs. **`AZURE_API_KEY` défini gagne** : le skill part sur Azure MAI (endpoint dans
`AZURE_IMAGE_ENDPOINT`, déploiement dans `AZURE_IMAGE_MODEL`, `MAI-Image-2.6-Flash` par défaut),
qui rend le texte d'une infographie sans faute et compose mieux une page. Sans cette clé,
retour à `OPENAI_API_KEY` et `gpt-image-2`. `--backend openai|azure` force la main.

La clé est lue dans l'environnement et n'est JAMAIS affichée, ni dans une erreur, ni dans
un journal. Un échec HTTP rend le message de l'API, jamais l'en-tête qui la porte.
"""

from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import os
import pathlib
import sys
import urllib.error
import urllib.request
import uuid

API = "https://api.openai.com/v1"

# L'endpoint MAI est propre a chaque ressource Azure AI Foundry : il n'a pas de valeur par
# defaut, il se donne par AZURE_IMAGE_ENDPOINT (forme https://<ressource>.services.ai.azure.com/mai/v1).
AZURE_API = os.environ.get("AZURE_IMAGE_ENDPOINT", "").strip().rstrip("/")
# Le nom du deploiement MAI se surcharge par AZURE_IMAGE_MODEL, ou par --model.
DEFAULT_MODEL_AZURE = os.environ.get("AZURE_IMAGE_MODEL", "").strip() or "MAI-Image-2.6-Flash"

# Mesuré sur l'API le 2026-09-08, ces bornes ne sont documentees nulle part et ne se
# devinent pas: un depassement rend un HTTP 400 `unsupported_request_value`.
AZURE_MAX_PIXELS = 1056768   # width * height
AZURE_MIN_SIDE = 768         # chaque cote
# `gpt-image-2` sait GÉNÉRER et RETOUCHER. `dall-e-3` ne sait que générer, et ne servirait
# donc que la moitié de ce skill.
#
# **Vérifier ce que le compte sert avant de croire cette ligne.** Elle a porté `gpt-image-1`
# pendant des mois après la sortie de `gpt-image-2`, sans que rien ne le signale : un modèle
# périmé ne renvoie pas d'erreur, il renvoie une image moins bonne. La commande qui tranche :
#
#   curl -s https://api.openai.com/v1/models -H "Authorization: Bearer $OPENAI_API_KEY" \
#     | python3 -c "import json,sys;print([m['id'] for m in json.load(sys.stdin)['data'] if 'image' in m['id']])"
DEFAULT_MODEL = "gpt-image-2"


def _backend(choice: str) -> str:
    """`auto` prend Azure des que la cle existe, sinon OpenAI."""
    if choice != "auto":
        return choice
    return "azure" if os.environ.get("AZURE_API_KEY", "").strip() else "openai"


def _key(backend: str) -> str:
    var = "AZURE_API_KEY" if backend == "azure" else "OPENAI_API_KEY"
    key = os.environ.get(var, "").strip()
    if not key:
        exemple = "'...'" if backend == "azure" else "'sk-...'"
        sys.exit(
            f"{var} n'est pas defini.\n"
            f"  export {var}={exemple}   (ou ajoutez-le a votre ~/.zshrc)"
        )
    return key


def _azure_dims(size: str) -> tuple[int, int]:
    """Traduit un `--size` OpenAI en width/height acceptes par MAI.

    MAI ne connait pas `size`: il l'accepte et l'IGNORE, en rendant du 1024x1024. Il faut
    donc convertir, en respectant deux bornes qui se contredisent (cote minimum 768, aire
    maximum 1056768): le ratio le plus etire possible est donc 1376x768."""
    if size in ("auto", ""):
        return 1024, 1024
    try:
        w, h = (int(v) for v in size.lower().split("x", 1))
    except ValueError:
        sys.exit(f"--size illisible: {size} (attendu LARGEURxHAUTEUR, ou auto)")
    if w <= 0 or h <= 0:
        sys.exit(f"--size invalide: {size}")

    ratio = w / h
    ratio_max = (AZURE_MAX_PIXELS / AZURE_MIN_SIDE) / AZURE_MIN_SIDE
    if ratio > ratio_max:            # trop panoramique
        return int(AZURE_MAX_PIXELS // AZURE_MIN_SIDE), AZURE_MIN_SIDE
    if ratio < 1 / ratio_max:        # trop en colonne
        return AZURE_MIN_SIDE, int(AZURE_MAX_PIXELS // AZURE_MIN_SIDE)

    # On ne redimensionne QUE si une borne l'exige: une taille deja valide sort intacte,
    # sinon un 1024x1024 legitime ressortirait en 1027x1028.
    if w * h > AZURE_MAX_PIXELS:
        facteur = (AZURE_MAX_PIXELS / (w * h)) ** 0.5
        w, h = max(1, round(w * facteur)), max(1, round(h * facteur))
    if min(w, h) < AZURE_MIN_SIDE:
        remonte = AZURE_MIN_SIDE / min(w, h)
        w, h = round(w * remonte), round(h * remonte)
    while w * h > AZURE_MAX_PIXELS:  # l'arrondi peut repasser d'un cheveu au-dessus
        if w >= h:
            w -= 1
        else:
            h -= 1
    # MAI rabote lui-meme au multiple de 32 inferieur: demander 1259x839 rend un fichier
    # 1248x832. Le faire ici pour que ce qu'on annonce soit ce qu'on obtient.
    w, h = max(AZURE_MIN_SIDE, w - w % 32), max(AZURE_MIN_SIDE, h - h % 32)
    return w, h


def _post(url: str, data: bytes, content_type: str, backend: str = "openai") -> dict:
    req = urllib.request.Request(url, data=data, method="POST")
    # Azure AI Foundry attend `api-key`, pas un Bearer: un Bearer y renvoie un 401 muet.
    if backend == "azure":
        req.add_header("api-key", _key(backend))
    else:
        req.add_header("Authorization", f"Bearer {_key(backend)}")
    req.add_header("Content-Type", content_type)
    try:
        with urllib.request.urlopen(req, timeout=600) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        try:
            message = json.loads(body)["error"]["message"]
        except Exception:
            message = body[:800]
        # Le 403 le plus frequent sur gpt-image-1 n'est pas une cle invalide: c'est une
        # organisation non verifiee cote OpenAI. Le dire evite de chercher au mauvais endroit.
        if exc.code == 403 and "verif" in message.lower():
            message += (
                "\n  -> gpt-image-1 exige une organisation VERIFIEE chez OpenAI "
                "(Settings > Organization > General > Verify)."
            )
        qui = "Azure MAI" if backend == "azure" else "OpenAI"
        if backend == "azure" and exc.code == 404:
            message += (
                "\n  -> le deploiement n'existe pas sur cet endpoint. Verifier --model et "
                "AZURE_IMAGE_ENDPOINT."
            )
        sys.exit(f"{qui} a repondu HTTP {exc.code}: {message}")
    except urllib.error.URLError as exc:
        sys.exit(f"appel impossible: {exc.reason}")


def _multipart(fields: list[tuple[str, str]], files: list[tuple[str, pathlib.Path]]) -> tuple[bytes, str]:
    """Encode un multipart/form-data. `fields` et `files` sont des LISTES de paires, pas des
    dicts : `image[]` doit pouvoir apparaitre plusieurs fois, ce qu'un dict interdit."""
    boundary = uuid.uuid4().hex
    out = bytearray()
    for name, value in fields:
        out += f"--{boundary}\r\n".encode()
        out += f'Content-Disposition: form-data; name="{name}"\r\n\r\n'.encode()
        out += value.encode() + b"\r\n"
    for name, path in files:
        ctype = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        out += f"--{boundary}\r\n".encode()
        out += f'Content-Disposition: form-data; name="{name}"; filename="{path.name}"\r\n'.encode()
        out += f"Content-Type: {ctype}\r\n\r\n".encode()
        out += path.read_bytes() + b"\r\n"
    out += f"--{boundary}--\r\n".encode()
    return bytes(out), f"multipart/form-data; boundary={boundary}"


def _save(payload: dict, out: pathlib.Path) -> list[pathlib.Path]:
    items = payload.get("data") or []
    if not items:
        sys.exit(f"reponse sans image: {json.dumps(payload)[:400]}")
    written: list[pathlib.Path] = []
    for i, item in enumerate(items):
        b64 = item.get("b64_json")
        if not b64:
            sys.exit("reponse sans b64_json (modele inattendu ?)")
        target = out if len(items) == 1 else out.with_stem(f"{out.stem}-{i + 1}")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(base64.b64decode(b64))
        written.append(target)
    return written


def _prompt(args: argparse.Namespace) -> str:
    if args.prompt_file:
        return pathlib.Path(args.prompt_file).read_text(encoding="utf-8")
    if args.prompt:
        return args.prompt
    sys.exit("il faut --prompt ou --prompt-file")


def _azure(args: argparse.Namespace, prompt: str, modele: str) -> dict:
    """Appelle MAI. Volontairement separe du chemin OpenAI: les deux APIs ne parlent pas la
    meme langue, et les melanger produirait des reglages avales en silence."""
    if not AZURE_API:
        sys.exit(
            "AZURE_IMAGE_ENDPOINT n'est pas defini.\n"
            "  export AZURE_IMAGE_ENDPOINT='https://<ressource>.services.ai.azure.com/mai/v1'"
        )
    w, h = _azure_dims(args.size)
    if f"{w}x{h}" != args.size.lower():
        print(f"[azure] --size {args.size} rendu en {w}x{h} (bornes du modele)", file=sys.stderr)

    # MAI ACCEPTE ces champs et les IGNORE: verifie le 2026-09-08, `n: 2` rend une seule
    # image et `quality` ne change rien. Se taire ici ferait croire qu'ils ont porte.
    avales = [nom for nom, val in (("--quality", args.quality if args.quality != "high" else None),
                                   ("--background", args.background),
                                   ("--output-format", args.output_format)) if val]
    if avales:
        print(f"[azure] ignore par MAI: {', '.join(avales)}", file=sys.stderr)

    if args.cmd == "edit":
        if getattr(args, "mask", None):
            sys.exit("--mask n'est pas supporte sur Azure MAI; relancer avec --backend openai")
        for chemin in args.image:
            if not pathlib.Path(chemin).is_file():
                sys.exit(f"fichier introuvable: {chemin}")
        # Le champ se nomme `image`, repete, la ou OpenAI veut `image[]`.
        fichiers = [("image", pathlib.Path(c)) for c in args.image]
        appel = lambda: _post(
            f"{AZURE_API}/images/edits",
            *_multipart([("model", modele), ("prompt", prompt),
                         ("width", str(w)), ("height", str(h))], fichiers),
            backend="azure",
        )
    else:
        corps = json.dumps({"model": modele, "prompt": prompt, "width": w, "height": h}).encode()
        appel = lambda: _post(f"{AZURE_API}/images/generations", corps, "application/json", backend="azure")

    # `n` est ignore par l'API: pour tenir la promesse du skill, on rappelle n fois.
    images, usage = [], {}
    for _ in range(max(1, args.n)):
        reponse = appel()
        images += reponse.get("data") or []
        for cle, val in (reponse.get("usage") or {}).items():
            usage[cle] = usage.get(cle, 0) + val
    return {"data": images, "usage": usage}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    for name in ("generate", "edit"):
        p = sub.add_parser(name)
        p.add_argument("--prompt")
        p.add_argument("--prompt-file", help="fichier texte contenant le prompt (recommande: il peut etre long)")
        p.add_argument("--out", required=True)
        p.add_argument("--backend", default="auto", choices=["auto", "azure", "openai"],
                       help="auto: Azure MAI si AZURE_API_KEY est defini, sinon OpenAI")
        p.add_argument("--model", default=None, help="defaut: MAI-Image-2.6-Flash sur Azure, gpt-image-2 sur OpenAI")
        p.add_argument("--size", default="1536x1024", help="1024x1024 | 1536x1024 (paysage) | 1024x1536 (portrait) | auto")
        p.add_argument("--quality", default="high", choices=["low", "medium", "high", "auto"])
        p.add_argument("-n", type=int, default=1, help="nombre de variantes")
        # Indispensable pour une PLANCHE de composants: sans canal alpha, chaque element
        # traine son rectangle de fond et ne se compose avec rien.
        p.add_argument("--background", choices=["transparent", "opaque", "auto"],
                       help="fond de l'image; 'transparent' exige --output-format png ou webp")
        p.add_argument("--output-format", choices=["png", "webp", "jpeg"],
                       help="format rendu par l'API")
        if name == "edit":
            p.add_argument("--image", action="append", required=True, help="image source, repetable")
            p.add_argument("--mask", help="PNG dont les zones TRANSPARENTES seront redessinees")

    args = ap.parse_args()
    prompt = _prompt(args)
    out = pathlib.Path(args.out)
    backend = _backend(args.backend)
    modele = args.model or (DEFAULT_MODEL_AZURE if backend == "azure" else DEFAULT_MODEL)

    if backend == "azure":
        payload = _azure(args, prompt, modele)
        for path in _save(payload, out):
            print(path)
        usage = payload.get("usage") or {}
        if usage:
            print(f"[tokens] {json.dumps(usage)}", file=sys.stderr)
        return

    if args.cmd == "generate":
        charge = {
            "model": modele, "prompt": prompt, "size": args.size,
            "quality": args.quality, "n": args.n,
        }
        if args.background:
            charge["background"] = args.background
        if args.output_format:
            charge["output_format"] = args.output_format
        # Une transparence demandee sans format qui la porte rend une image opaque en
        # silence: le dire ici evite de chercher du cote du prompt.
        if args.background == "transparent" and charge.get("output_format") == "jpeg":
            sys.exit("--background transparent est incompatible avec --output-format jpeg")
        body = json.dumps(charge).encode()
        payload = _post(f"{API}/images/generations", body, "application/json")
    else:
        fields = [
            ("model", modele),
            ("prompt", prompt),
            ("size", args.size),
            ("quality", args.quality),
            ("n", str(args.n)),
        ]
        if args.background:
            fields.append(("background", args.background))
        if args.output_format:
            fields.append(("output_format", args.output_format))
        files = [("image[]", pathlib.Path(p)) for p in args.image]
        if args.mask:
            files.append(("mask", pathlib.Path(args.mask)))
        for _, path in files:
            if not path.is_file():
                sys.exit(f"fichier introuvable: {path}")
        data, ctype = _multipart(fields, files)
        payload = _post(f"{API}/images/edits", data, ctype)

    for path in _save(payload, out):
        print(path)
    usage = payload.get("usage") or {}
    if usage:
        print(f"[tokens] {json.dumps(usage)}", file=sys.stderr)


if __name__ == "__main__":
    main()
