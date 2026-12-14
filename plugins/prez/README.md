# prez

The `/prez` skill prepares a spoken presentation of 3 to 6 slides. Each slide is a generated image. The speaker notes sit next to the image, never on it.

## When to use it

- For a topic you present out loud, with few slides and speaker notes.

## What it produces

- `atelier.html`: review, notes, prompts, variants.
- `prez.html`: full-screen projection.

You can regenerate one slide alone, without redoing the others.

## Install

In one step (Claude Code 2.1.275 or later):

```text
/plugin install prez --marketplace feraudet/skills
```

In two steps:

```text
/plugin marketplace add feraudet/skills
/plugin install prez@feraudet
```

## Requirements

- The `infographie` plugin.
- An image API key: `AZURE_API_KEY` and `AZURE_IMAGE_ENDPOINT`, or `OPENAI_API_KEY`.
- Python 3.
- ImageMagick.

## Limits

- The buttons and help text of the HTML workshop page (`templates/atelier.html`) are in French. The slides and the speaker notes follow the language chosen at the start.
