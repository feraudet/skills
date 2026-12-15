#!/usr/bin/env python3
"""Generates the illustration of a plugin (or of the home page) with an image model on OpenRouter.

Usage: python3 scripts/illustrate.py <name> [--ratio 16:9] [--out-dir site/public/img]

Reads the shared style (scripts/illustrations/style.txt) and the scene of <name>
(scripts/illustrations/<name>.txt), then writes:
  - scripts/illustrations/raw/<name>.png: the raw image (ignored by git)
  - <out-dir>/<name>.webp: 1600 px wide, for the site (needs cwebp)
  - <og-dir>/<name>.jpg: 1200 px wide, for the Open Graph images (needs ImageMagick)

Environment:
  OPENROUTER_API_KEY  required, never printed
  ILLUSTRATE_MODEL    optional, default google/gemini-nano-banana-3
"""
import argparse
import base64
import json
import os
import subprocess
import sys
import urllib.error
import urllib.request

DEFAULT_MODEL = "google/gemini-nano-banana-3"
NO_TEXT = "No text, no letters, no logos, no UI writing."
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SCENES = os.path.join(HERE, "illustrations")


def build_prompt(style: str, scene: str) -> str:
    return f"{style.strip()}\n\nScene: {scene.strip()}\n\n{NO_TEXT}"


def request_body(prompt: str, ratio: str, model: str) -> dict:
    return {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "modalities": ["image", "text"],
        "image_config": {"aspect_ratio": ratio},
    }


def extract_image(response: dict) -> bytes:
    if "error" in response:
        sys.exit(f"OpenRouter error: {response['error'].get('message', response['error'])}")
    message = response["choices"][0]["message"]
    images = message.get("images") or []
    if not images:
        sys.exit(f"No image in the answer: {str(message.get('content'))[:500]}")
    return base64.b64decode(images[0]["image_url"]["url"].split(",", 1)[1])


def derived_files(name: str, out_dir: str, og_dir: str) -> dict:
    return {
        "png": os.path.join(SCENES, "raw", f"{name}.png"),
        "webp": os.path.join(out_dir, f"{name}.webp"),
        "jpg": os.path.join(og_dir, f"{name}.jpg"),
    }


def api_key() -> str:
    key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if not key:
        sys.exit("OPENROUTER_API_KEY is not set")
    return key


def call(body: dict, key: str) -> dict:
    req = urllib.request.Request(
        "https://openrouter.ai/api/v1/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json", "X-Title": "feraudet-skills"},
    )
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        try:
            return json.load(e)
        except ValueError:
            sys.exit(f"OpenRouter HTTP {e.code}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate a plugin illustration")
    parser.add_argument("name")
    parser.add_argument("--ratio", default="16:9")
    parser.add_argument("--out-dir", default=os.path.join(ROOT, "site/public/img"))
    parser.add_argument("--og-dir", default=os.path.join(ROOT, "site/assets/og"))
    args = parser.parse_args()

    with open(os.path.join(SCENES, "style.txt")) as f:
        style = f.read()
    with open(os.path.join(SCENES, f"{args.name}.txt")) as f:
        scene = f.read()
    model = os.environ.get("ILLUSTRATE_MODEL", DEFAULT_MODEL)

    response = call(request_body(build_prompt(style, scene), args.ratio, model), api_key())
    image = extract_image(response)

    files = derived_files(args.name, args.out_dir, args.og_dir)
    for path in files.values():
        os.makedirs(os.path.dirname(path), exist_ok=True)
    png, webp = files["png"], files["webp"]
    with open(png, "wb") as f:
        f.write(image)
    subprocess.run(["cwebp", "-quiet", "-q", "80", "-resize", "1600", "0", png, "-o", webp], check=True)
    # JPEG copy read at build time by site/app/og (the Open Graph renderer does not read WebP).
    subprocess.run(["magick", png, "-resize", "1200x", "-quality", "82", files["jpg"]], check=True)
    cost = (response.get("usage") or {}).get("cost")
    print(f"{webp}: {os.path.getsize(webp) // 1024} KB, cost {cost} $")


if __name__ == "__main__":
    main()
