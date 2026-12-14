# infographie

The `/infographie` skill produces infographics and slide sets in three ways: image generation (Azure MAI or OpenAI), a hybrid path (generated illustrations and exact SVG text), and a YAML engine that uses no model. It ships 37 visual styles with previews, plus prompt and review rules (accents, touch-ups).

## When to use it

- For an illustration meant for humans: a chain of steps, a comparison, a teaching diagram, a slide.
- Not for a versioned technical diagram.

## What it produces

- A PNG.
- On the hybrid path: SVG, vector PDF and PNG @2x.

## Install

In one step (Claude Code 2.1.275 or later):

```text
/plugin install infographie --marketplace feraudet/skills
```

In two steps:

```text
/plugin marketplace add feraudet/skills
/plugin install infographie@feraudet
```

## Requirements

- Python 3.10+ with `pip install -r requirements.txt` (Pillow, numpy, opencv-python, PyYAML).
- `rsvg-convert` and ImageMagick 7 for the hybrid path.
- Chromium for the engine.
- `AZURE_API_KEY` and `AZURE_IMAGE_ENDPOINT` (`AZURE_IMAGE_MODEL` is optional), or `OPENAI_API_KEY`.

## Limits

- The hybrid examples first require you to generate a sheet of illustrations.
- Some fonts and some paths are the macOS ones.
- `setup-key.sh` only works on macOS and for OpenAI.
- The AWS and Azure icons are not included (vendor licenses).
- The gallery of style guides (`scripts/galerie.py`) shows a few labels in French. The text of the images and decks follows the user's language. The French proofreading steps only apply to French content.
