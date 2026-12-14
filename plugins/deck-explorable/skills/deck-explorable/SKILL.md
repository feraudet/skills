---
name: deck-explorable
description: "Build and publish a deck that you present with the arrow keys and explore by clicking into detail pages (main thread, details, breadcrumb, plan), as one self-contained HTML file, ready to publish as a private artifact. Use when \"/deck-explorable\", « deck à explorer », « deck explorable », « deck multidimensionnel », « ajoute un détail au deck », \"explorable deck\", \"deck to explore\", \"multidimensional deck\", \"add a detail to the deck\"."
---

# Skill: deck-explorable

**Triggers**: `/deck-explorable`, `deck à explorer`, `deck explorable`, `deck multidimensionnel`, `ajoute un détail au deck`, `explorable deck`, `deck to explore`, `multidimensional deck`, `add a detail to the deck`

**Description**: A deck that you present like a deck and explore like a website: a thread of pages that you step through with the arrow keys, and detail pages that you open with a click. The engine lives in this skill, each project only writes its pages.

---

## Instructions

**Language**: write everything this skill produces for the user (messages, questions, deck pages) in the user's language, in simple words and short sentences, with no em-dash or en-dash. The examples below are in English: translate them when the user speaks another language. The labels of the engine (buttons, « Détail → », « Aussi depuis », footer help) and the cover page written by `init.py` stay in French: they come from `runtime/` and `scripts/init.py`.

In commands, `$S` means the folder of this skill (the « Base directory » announced when the skill loads): start each command with `S="${CLAUDE_SKILL_DIR}";`. The full spec is in `$S/docs/spec.md`.

Prerequisites: Python 3.10 or later, no external library. To check the rendering, a driven browser (for example the Playwright MCP) is useful but not required.

### Improve this skill at each use

Each use leaves the skill better. A trap you hit, a missing brick, a fix that the user had to ask for: fix it in the skill (runtime, scripts, this file), with TDD and a test in `$S/tests/` that fails first, then write one line in `$S/docs/ameliorations.md` (date, request or finding, what changed). Run the whole suite: `cd $S && python3 -m unittest discover -s tests`. If the skill lives in a repo, commit only its files, and only on request. Tell the user in one line what was added.

### Where a deck lives

A deck is a folder, in the project repo (for example `docs/deck/`), committed with it. Ask the user for the location if it is not already known. `dist/` (the assembled HTML) is not committed.

```
deck.json         title, theme, thread (fil), sections, URL of the artifact
pages/<id>.html   one page per file
images/           the images of the pages
```

### `init`

```bash
S="${CLAUDE_SKILL_DIR}"; python3 $S/scripts/init.py <folder> "<title>"
```

Creates `deck.json`, `pages/cover.html`, `images/` and `.gitignore`. Refuses a folder that already has a `deck.json`.

### Write a page

- File `pages/<id>.html`, id in lower case letters, digits and hyphens (64 at most), equal to the file name.
- Optional first line: `<!-- titre: Egress | parent: securite -->`. The title is used by the breadcrumb and the plan (otherwise the first `<h1>` or `<h2>`). The parent is only useful to force where a detail attaches.
- Then a single `<section class="page" id="<id>">`. The canvas is 1920×1080: think big (title 56 to 88 px, text 24 to 32 px, never under 20 px).
- CSS bricks: `cartes` + `carte`, `colonnes`, `tableau` (and `tableau serre` for a long list), `fleche` (`<p class="fleche" aria-hidden="true">→</p>` between two blocks of a diagram, turns downward on a phone), `chiffre`, `pastille` (`vert`, `orange`, `rouge`, `bleu`, `gris`), `legende`, `image`, `note`. Inline style is still allowed.
- Link to a page: `<a href="#egress">`, or `data-vers="egress"` on a whole card or table row. The engine adds the « Détail → » arrow by itself.
- External link: `https://` or `mailto:` only.
- Forbidden (the check refuses it): script, `on*` attributes, `srcdoc`, `iframe`, `style`, `meta`, `form`, `object`, image outside `images/`, `data:` or `http://` link, em-dash, more than 200 elements or 1 200 words per page.
- A page that is not in `fil` is a detail page. No hard-coded « Retour » (back) link: the breadcrumb shows the path actually followed (a breadcrumb with several strands), with an « Aussi depuis » (also from) line for the other pages that lead to it, and the Back button goes back up this path. A fixed link to a single parent would contradict the path when the page can be reached from several places.
- One idea per page. A rich topic splits into one thread page that sums it up, and detail pages that go deeper.
- The thread is short (8 to 10 pages) and tells a story: project, how it works, what protects, path, status, what blocks, what we ask for. The rest (spec, architecture, roadmap, questions) goes into hub pages by theme, reached from the thread, never mixed into the thread: a thread that mixes specs, roadmap, architecture and remaining work becomes unreadable.
- Each thread page has clickable elements: each card, row or box that has a detail carries `data-vers`. The check reports a thread page with no click (except the first and the last). This is what lets you go into detail on a topic from each page.
- The thread starts with the what and the why: after the cover, a « The project » page (the problem, what we build, for whom), then a « The path » page that defines the steps (lots, phases) before any status page. Each project term (lot, shadow mode, agent name) is defined before it is used, cover included.

### « Ajoute un détail sur X » (add a detail about X)

1. Write `pages/<id>.html`.
2. Add the link from the parent page (a `data-vers` card or an `<a href="#id">`).
3. Run the check.

### Check and assemble

```bash
S="${CLAUDE_SKILL_DIR}"; python3 $S/scripts/check.py <folder>
S="${CLAUDE_SKILL_DIR}"; python3 $S/scripts/build.py <folder>
```

`check.py` exits 1 and lists the errors (one per line, with the file). `build.py` runs the check again, then writes `<folder>/dist/deck.html`, a single file with no dependency, images included (15 MB at most).

### Check in the browser

For a new runtime, or a deck that changes a lot: serve `dist/` with `python3 -m http.server <free port> --bind 127.0.0.1` (the Playwright MCP refuses `file://`), open it with the driven browser and add `?v=N` after each build (the cache keeps the old page), test arrows, click, Escape, plan, and read the console: no error. Then **always** the phone format: window 390×844 and `dark` media, and go through all pages with `deck.aller(id)`, looking for a horizontal overflow or a text block less than 90 px wide (broken words). A shared deck is often read on a phone, in dark mode. In desktop format (1440×900), also check that no page goes over 1080 px (`page.scrollHeight`): the engine shrinks a page that is too tall, but a page that goes far over becomes too small, so it is better to split it. Stop the server afterwards.

### `publie`

1. `check.py` then `build.py`.
2. If the Artifact tool is available, publish `<folder>/dist/deck.html`: the first time without `url` (private artifact, `icon: presentation`), then write the URL in `deck.json` (`"artifact"`). The next times: same `url`, no `icon`. Without the Artifact tool, give the path of `dist/deck.html`, which opens as is in a browser.
3. If the repo keeps a `.urls` file, add the URL to it, in the format `DECK_<NAME>=<url>`.
4. Give the URL to the user. Do not push anything without their approval.

### Navigation (to explain it)

→ or space: next page of the thread (from a detail: the next thread page). ←: previous page of the thread, or up one level from a detail. Click: open a detail. Escape: back to the thread page you started from. P: plan. F: full screen. The address carries the page id (`#egress`): a link you send opens this detail. On a phone, vertical reading, ← → buttons in the footer and finger swipe.

### Import a Slides deck

```bash
S="${CLAUDE_SKILL_DIR}"; python3 $S/scripts/from_slides.py <folder of the Slides files> <deck folder> --blobs <images folder>
```

First read the Slides deck files with the Artifact tool (`action: read`, `paths`: `project/deck.json` and each `project/slides/<id>.html`) and download its `/_blob/<id>` images. The order becomes the thread, the sections follow.

## Improvement

This skill improves with use: any correction from the user, failing command or trap you hit is fixed here, at the step it concerns, with the date and the reason, and is noted in `docs/ameliorations.md`.
