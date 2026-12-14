---
name: prez
description: "Use when the user has to present a topic out loud and wants slides generated as images (Azure MAI or OpenAI, through the infographie skill) with speaker notes beside them, or when they ask for \"une prez\", \"des slides pour présenter\", \"un atelier de slides\", \"a prez\", \"slides to present\", \"a slides workshop\", \"/prez\"."
---

# Prez: a deck of generated images, its speaker notes, and the workshop to work on it

**Language**: write everything this skill produces for the user (messages, questions, speaker
notes, text of `notes.json`) in the user's language. The text in the images follows the language of
the slides chosen at step 1. The templates below are in English: translate them when the user speaks
another language.

## What it is

A short presentation (3 to 6 slides) where each slide is **an image generated** by the
infographie skill, and where what the speaker says lives **beside** the image, never on it.
The HTML workshop brings the two together: the image, its editable notes, the text that the image carries
(to proofread against the rendering), the prompt sent, and a full-screen Present mode with a timer.

**REQUIRED SUB-SKILL:** infographie (plugin `infographie`), for the style guide, the
prompt rules and `deck.sh`. This skill only adds the presentation layer: the split, the notes,
the workshop.

## Prerequisites

- The `infographie` skill installed. In commands, `$INFOGRAPHIE` means its folder
  (its « Base directory »). To find it:
  `find ~/.claude -path '*skills/infographie/scripts/deck.sh' 2>/dev/null | head -1`, then
  go up two levels.
- An image API key in the environment, as for infographie: `AZURE_API_KEY` and
  `AZURE_IMAGE_ENDPOINT` (Azure MAI), or `OPENAI_API_KEY` (OpenAI). The details are in the
  SKILL.md of infographie, section "What you need before you start".
- Python 3, and ImageMagick (`magick`) to proofread the images zoomed in.
- In commands, `$S` means the folder of this skill.

## One folder per prez, all local

```
~/Desktop/<topic>-prez/
  prompts/   _charte.txt + 01-slug.txt …     input of deck.sh, one file per slide
  slides/    01-slug.png + 01-slug-full.txt  output of deck.sh, real prompt next to the PNG
  notes.json titles, text carried by the image, speaker notes, requested edits
  atelier.html                               generated, to work: notes, prompts, variants
  prez.html                                  generated, to project: the images only, full screen
```

Rejected versions of a slide stay in `slides/` under an explicit name
(`03-practice-v1-rejected.png`): the PNG with the canonical name is always the kept version.

## Procedure

1. **Frame with `AskUserQuestion`, in one go**: the thread (two or three splits
   proposed, the first one recommended) and the language of the slides. The speaker notes are
   in the language of the presentation, which can differ from the language of the slides. The style guide is
   chosen as in infographie: first look for an image already validated on the topic.
2. **Write the prompts** in `prompts/`, following the infographie rules (content then
   style guide, labels word for word, `CRITICAL TEXT RULE` for everything that is projected).
   A `--dry-run` before spending.
3. **Generate**: `$INFOGRAPHIE/scripts/deck.sh prompts/ slides/`.
4. **Proofread each image zoomed in**, not by eye: `magick … -crop … -resize 300%` on
   each monospace line and each identifier. A hyphen rendered as `=` or an extra letter
   means a new generation (an edit does not fix text). Only show the user
   proofread images.
5. **Write `notes.json`**: `$S/scripts/build.py <dir> --init` creates its skeleton from
   `slides/*.png`, then fill in each slide (format below).
6. **Build and open**: `$S/scripts/build.py <dir>` produces `atelier.html` (work) and
   `prez.html` (projection: F full screen, arrows or click, N hides the counter). Open
   the workshop once, then do not open it again at each build: the user reloads the page.
   Give the path, and remind them that the notes changed in the page come back through
   « Télécharger notes.json » (download, to put back in the folder) or « Copier notes.json » (copy).
7. **Edit loop**: the user fills in « Retouches à demander » (edits to request) on a slide, sends back
   their `notes.json`. Read the `retouches` field, change the prompt of the slide, regenerate
   **this slide only** (`$INFOGRAPHIE/scripts/openai-image.py generate --prompt-file`,
   concatenating the content and `_charte.txt`), proofread zoomed in, replace the canonical PNG, rename
   the old one to `-vN-<reason>.png`, empty `retouches`, rebuild.

## Format of `notes.json`

```json
{
  "title": "Serena workshop", "subtitle": "framing + 3 slides", "slug": "serena-prez",
  "slides": [
    {
      "id": "02", "eyebrow": "Slide 2 · Tool",
      "title": "Serena: a language server for the agent",
      "file": "slides/02-serena.png", "prompt": "slides/02-serena-full.txt",
      "said": [["titre", "Serena: a language server for the agent"],
               ["understand", "get_symbols_overview : the file's map · find_symbol : …"]],
      "notes": ["Serena is an MCP server that gives the agent a <b>language server</b>.",
                "Understand: <code>get_symbols_overview</code> gives the map of a file without reading it."],
      "retouches": "",
      "alternatives": [{"file": "slides/02-serena-v1-rejected.png", "label": "v1, made-up title"}]
    }
  ]
}
```

- `said`: the text that the image must carry, zone by zone, **as written in the
  prompt**. It is the proofreading list: each entry is compared with the rendering.
- `notes`: light HTML allowed (`<b>`, `<code>`), one idea per bullet, four to eight bullets.
  What does not fit on the slide goes here, it is the infographie principle (« la carte
  porte le titre, la voix porte le détail »: the card carries the title, the voice carries the detail).
- `alternatives`: optional, to compare a rejected generation in the workshop.

## What fails

| Symptom | Cause | Fix |
|---|---|---|
| The prompt does not show in the workshop | `prompt` points to a missing file | `build.py` inlines the text at build time; check the path, `-full.txt` for deck.sh |
| The edited notes are gone | `localStorage` draft, invalidated at each build | have `notes.json` downloaded **before** rebuilding |
| An image does not show | wrong relative path, or workshop opened from another folder | `build.py` refuses a missing image; open `atelier.html` in place |
| A validated slide changed | `deck.sh` run again to fix another one: it regenerates **everything** | a single slide is regenerated with `openai-image.py generate --prompt-file` on `slides/NN-slug-full.txt` (content + style guide already assembled) |
| A word rendered wrong (`inftantCoof`, `$$$$ARGS`) | identifier with no space or repeated symbol, see `style.md` of infographie | replace the example with a word that can be split, or spell out the quantity (« EXACTLY THREE dollar signs »); then regenerate, never edit |
| MAI answers `HTTP 400 … blocked by label 'BingBlockList'` or `'DallEBlockList'` | a word of the prompt triggers the Azure filter, without saying which one (seen on « peu cher » and « blocs HCL ») | split: one call per panel, then one per line, in 768x768; reword the guilty line and regenerate |
| A word rendered wrong three times in a row | the model does not read the word (`instanceof`, `eslint`, `README` alone, « supprimer », « Essayer », « seule ») | reword rather than insist: « retirer », « Tester », « le projet annonce »; keep the exact term in the notes |
| « règle » comes out as « rêgle », « chaque » as « cnaque », « sous-répertoire » as « répeitoire » | measured on a deck of about ten slides: twice each, on MAI | say in the style guide « règle est spelled r-è-g-l-e with a GRAVE accent » (was enough for « règle »); replace « sous-répertoire » with « un dossier » and « à chaque commit » with « à tous les commits »; « avertissement » with « alerte » |
| A slide shared between two decks diverges | the prompt was fixed in one folder, the image of the other one stayed | after a fix on a shared slide (the framing), copy the prompt **and** regenerate in both decks; `diff` the two `-full.txt` to check it |
| Two slides look too much alike | same three-panel layout everywhere | vary: numbered chain, two by two grid, two columns, see `style.md` |

## Skill files

- `scripts/build.py`: `notes.json` + template → `atelier.html`. `--init` for the skeleton.
- `templates/atelier.html`: the work template, `__DECK_JSON__` and `__TITLE__` replaced at build time.
- `templates/prez.html`: the projection template, `__FILES_JSON__` and `__TITLE__`.
  No dependency apart from Google Fonts, works on `file://`.

## Improvement

This skill improves with use: any correction from the user, failing command or trap you hit is fixed here, at the step it concerns, with the date and the reason.
