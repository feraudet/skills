# Spec: deck-explorable skill

## Goal

A deck that you present like a deck and explore like a website.

- In a meeting, you step through a thread of pages with the arrow keys, and you open a detail when a question comes up.
- After the meeting, the manager or the architects open the same link and go wherever they want, by clicking.
- The skill applies this concept to any project: the engine is written once, each project only writes its pages.

## Out of scope

- No manual editing in the browser, no comments, no PPTX or PDF export.
- No full-text search, no server, no database.
- The skill writes nothing in the OpenSpec specs of a project: it is a side tool.

## What the skill contains

Skill folder:

| Path | Role |
|---|---|
| `SKILL.md` | Triggers and instructions for Claude |
| `runtime/deck.html` | Page template: the shell, with markers where the build injects the CSS, the JS and the pages |
| `runtime/deck.css` | 16:9 canvas, layout bricks, theme through CSS variables, light and dark mode |
| `runtime/deck.js` | Navigation, breadcrumb, plan, address, full screen |
| `scripts/check.py` | Check of a deck before assembly |
| `scripts/build.py` | Assembles a deck into one self-contained HTML file |
| `tests/` | Tests of the check, the assembly and the navigation |
| `docs/spec.md` | This document |
| `docs/ameliorations.md` | The improvement log, one line per use that changed the skill |

No external dependency in the produced page: no CDN, no required remote font (a Google Fonts font is still allowed, with a system fallback).

## The format of a deck

A deck is a folder. For this project: `Docs/deck/` in the repo, on the branch `feat/lot-0`, committed with the project. The assembled HTML is not committed (`Docs/deck/.gitignore` ignores `dist/`).

### `deck.json`

```json
{
  "titre": "Demo platform: pilot spec",
  "theme": {"fond": "#F5F7FA", "texte": "#3D4F61", "titres": "#1B2A4A", "accent": "#2F80ED", "accent2": "#27C3A8", "police_titres": "Space Grotesk", "police_texte": "IBM Plex Sans"},
  "fil": ["cover", "etat", "pilote", "architecture"],
  "sections": [{"titre": "Where we stand", "debut": "cover"}, {"titre": "Design", "debut": "architecture"}],
  "artifact": "<URL of the published artifact>"
}
```

- `fil`: the pages you step through with the arrow keys, in order.
- `sections`: split of the thread, for the plan.
- `artifact`: the published URL, written at the first `publie`.

### `pages/<id>.html`

- One file per page, id in `[a-z0-9-]{1,64}`, equal to the file name.
- The file contains a single `<section class="page" id="<id>">`, on a 1920×1080 canvas.
- Optional header as an HTML comment on the first line: `<!-- titre: Egress | parent: securite -->`. The title is used by the breadcrumb and the plan. Without a title, the first `<h1>` or `<h2>` is the title.
- A page that is not in `fil` is a **detail page**. Its parent is the one in the header, otherwise the first page that leads to it (thread order, then alphabetical order of ids).
- The CSS bricks: `cartes`, `carte`, `tableau`, `chiffre`, `pastille` (with `vert`, `orange`, `rouge`, `bleu`, `gris`), `legende`, `image`, `note`, `colonnes`. Inline style is still allowed.

### Links

- To a page of the deck: `<a href="#egress">`. Any element can become clickable with `data-vers="egress"` (a whole card, a table row).
- A clickable element carries a visible marker (arrow or underline), so that you know where to click during a presentation.
- To the outside: `<a href="https://...">`, opened in a new tab.

## Navigation

| Action | Effect |
|---|---|
| → or space | Next page of the thread. On a detail page: the thread page after the one you started from |
| ← | Previous page of the thread. On a detail page: up one level |
| Click on an internal link | Opens the detail page |
| Escape | Back to the thread page you started from |
| P or « Plan » button | Opens the plan; a click on a page goes there |
| F | Full screen |
| Browser Back | Page seen before |

- At the top, the breadcrumb: « Architecture › Security › Egress ». Each item is clickable.
- At the bottom, the position in the thread (« 4 / 26 ») and, on a detail page, « détail ».
- The address carries the page id (`#egress`): a link you send opens this detail directly.
- The plan shows the thread in columns by section, and under each page the tree of its details. Pages already seen during the visit are greyed out (in the tab's memory only).
- The canvas keeps its 16:9 ratio and scales to the window. On a phone, the page switches to vertical reading, without scaling, and stays navigable.

## The check (`check.py`)

It refuses (exit code 1, one line per defect, with the file):

- an empty `fil`, a thread id without a file, a section that starts on a page outside the thread;
- an internal link to a page that does not exist;
- a page that nothing reaches (neither the thread nor a link);
- a declared parent that does not exist, or a cycle of parents;
- a page with more than 200 elements or more than 1 200 words;
- a `font-size` under 20 px;
- an em-dash or en-dash in the text;
- a `<script>`, an `on*=` attribute or a `javascript:` URL in a page;
- an image that is not a file of the `images/` folder (an `https://` image would make a request when the deck opens);
- a duplicate attribute, a CSS function outside the allow list (`url(`, `image-set(`, `attr(`…), an external SVG reference (`fill="url(https://…)"`), an `href` outside `<a>` that does not point to `#id`.

It reports without refusing (code 0): a detail page more than three levels from the thread, a detail page without a back link to its parent in the text (the breadcrumb is enough, it is advice).

## The assembly (`build.py`)

- Runs the check first, stops if it fails.
- Produces `dist/deck.html`: the shell, the CSS, the JS, then each page in a `<template>`, and the images as `data:` URIs (overall size under 15 MB, otherwise refused).
- The theme of `deck.json` becomes CSS variables, with a computed dark version and a light or dark setting that follows the system.
- The result is stable: two builds of the same folder give the same file.

## The flow in Claude Code

- `init`: creates the folder, `deck.json`, `pages/cover.html`, `.gitignore`.
- « ajoute un détail sur X » (add a detail about X): writes `pages/<id>.html` and adds the link from the parent page.
- `publie`: check, assembly, publication as a private artifact on the URL of `deck.json` (the first time: new URL, icon `presentation`), URL added to `.urls` if the repo keeps one.
- Each use improves the skill: a trap you hit or a missing brick is written into the skill, with a test, and one line in `docs/ameliorations.md`.

## Import of a Slides deck

The slides of an existing Slides deck become the thread, in the same order. Their HTML already uses inline styles: `from_slides.py` takes them over, replacing the `<x-icon>`, `<x-shape>` and `/_blob/` images (images downloaded into `images/`). The detail pages are then written by hand, from the specs and the documents of the project.

## Tests

- `check.py`: one test deck per defect, refused, plus a valid deck.
- `build.py`: the produced page contains each page once, no network call, and two builds give the same file.
- Navigation: a test in a browser (Playwright MCP, during development) checks the arrows, the click, Escape, the plan, the address and the browser Back. During development, the browser console must stay free of errors.
