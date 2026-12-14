---
name: infographie
description: "Generates and edits infographics and slide decks, through image generation (Azure MAI or OpenAI), through a hybrid path (generated components, exact SVG text) or through a YAML engine with no model, with a visual charte that stays stable from one time to the next. Use when \"/infographie\", « génère une infographie », « fais-moi un schéma illustré », « diagramme en image », « illustration explicative », « modifie cette image », \"generate an infographic\", \"make me an illustrated diagram\", \"diagram as an image\", \"explanatory illustration\", \"edit this image\"."
---

# Skill: infographie

**Triggers**: `/infographie`, `génère une infographie`, `fais-moi un schéma illustré`, `diagramme en image`, `illustration explicative`, `modifie cette image`, `generate an infographic`, `make me an illustrated diagram`, `diagram as an image`, `explanatory illustration`, `edit this image`

**Description**: Generates and edits infographics and slide decks, through Azure MAI or OpenAI, with a visual charte that stays stable from one time to the next.

---

## Instructions

In the commands, `$S` stands for the folder of this skill (the "Base directory" announced when
the skill loads): start each command with `S="${CLAUDE_SKILL_DIR}";`. Relative paths (`scripts/`, `engine/`, `chartes/`, `exemples/`)
start from this folder. The prerequisites (API keys, tools) are in "What you need before you
start".

**Language**: write everything this skill produces for the user (messages, questions, and the
text in the images and decks) in the user's language. The templates below are in English: translate
them when the user speaks another language. The steps marked "when ... in French" only apply to
French text; their French examples are data, keep them as they are.

### Look at every generated image, over several rounds

**CRITICAL**: open with `Read` every sheet, every cut-out component and every final render
(SVG or captured HTML, including the final state of an animation), then fix and look again.
Never deliver a render I have not seen, and never stop at the first round: an infographic
is reworked over several rounds, until nothing is left to fix.

### Improve this skill at every use

**CRITICAL**: every use of `/infographie` must leave the skill better than before.
During and at the end of every use:

- **A trap you hit** (recurring mistake, API refusal, instruction ignored by the model)
  is written here, in the section it concerns, with the date and what worked around it.
- **A charte that rendered badly** is fixed in `chartes/<nom>.txt`, not only in the
  prompt of the day, and its preview is redone if the fix changes its render.
- **An edit the user had to ask for** (unreadable text, element not understood) becomes a
  content-writing rule, so it does not have to be asked for again.
- **A missing tool or script** that had to be hacked together by hand is added to `scripts/`.

Do it as you go, in the same turn as the discovery, without waiting to be
asked. Tell the user in one line what was added to the skill.

### Generation is the default path

**CRITICAL**: produce infographics with `scripts/openai-image.py`, **always**, unless
the user explicitly says otherwise. Do not ask the question again.

The script picks its backend on its own: Azure MAI (`MAI-Image-2.6-Flash` by default) if `AZURE_API_KEY` is set,
otherwise `gpt-image-2`. See "What you need before you start" for what MAI does
best, and the four things it cannot do at all.

The `engine/` engine stays installed and working. It only comes out on a named request
("make me the YAML", "render it with the engine"), or when a constraint makes it
necessary and the user has approved it: a diagram that must live in a repo and be fixed
line by line, or a render to reproduce down to the pixel.

An edit of an existing image stays `edit`, never a regeneration.

**A project that has already chosen an engine theme keeps it.** If the project memory imposes
a theme of `engine/`, the engine renders in one second, exact text, with no question about the charte
and no paid call. Before starting the generation, look in the project memory for an already
approved charte; if it is an engine theme, that is the path, and a "quick" request confirms it.

**"Regenerate" an existing image: first look for the script that rendered it.** An image
to "regenerate by MAI" may come from the hybrid path (a `@2x.png` gives it away, and no prompt
exists). The script is copied into the working folder, fixed, rerun: exact text,
zero calls. Find it with `grep -rl "<un libellé de l'image>" --include=*.py`, not with a
`find /` (too slow).

#### The two paths

**The engine (`engine/`): a structure in YAML, a theme, a PNG.** No model call,
so free, instant and reproducible to the pixel. The text is HTML, so **exact**:
no truncation, no invented word, no element that drops out, and accents come through.
It knows columns, panels, gates, logo chips, and an oriented ring
(`type: radial` with `arrows: true`). What it still has for itself is no longer the long note,
which generation also carries: it is **fidelity**. The engine renders exactly what
the YAML says, while generation renders a beautiful interpretation of what you describe to it.

```bash
engine/render.py <spec.yaml> --theme notebook --out sortie.png
```

**Generation (`scripts/openai-image.py`): one prompt, one image.** More beautiful, more
lively, with real illustrations. Measured on 2026-09-01 on twenty-five labels, a
ring and eight panels: **all exact, accents included, nothing truncated or forgotten**.
So the number of labels is not the limit. Measured again on 2026-09-01 on a
full sheet, ring and eight panels in a single call: the notes of twenty to
twenty-five words come out **exact**, accents included. The old limit of five words per
line is lifted. What it still cannot do: make the same image twice,
be edited line by line, and respect a quantity you do not impose on it (a grid
requested without dimensions comes out as 5 by 3 instead of 6 by 6).

#### A measured trap, to announce in the "generation" option

The model **invents a title** when the prompt does not ask for one: two times out of two, on
images that already carried their title elsewhere. Give it one explicitly rather
than asking it to put none.

### The engine, in practice

A diagram is **a structure YAML** plus **a theme**. The same YAML renders in
any theme: changing style is one word on the command line.

The format is deliberately poor, eight constructs and not one more, because a
rich format cannot be reread:

| Block | What it does |
|---|---|
| `columns` | puts its children side by side |
| `panel` | a frame with a titled banner, `accent:` gives its colour |
| `card` | a card, with `n:` to number it, `icon:`, `dashed:`, `arrow:` |
| `gate` | a dotted line that carries a word: the condition, drawn |
| `radial` | a centre and nodes placed in a circle; `arrows: true` orients them as a cycle |
| `chips` | a row of logo chips, `icon:` names a file in `assets/logos/` |
| `legend` | severity chips, `level:` is `critical`, `warning` or `info` |
| `inconnu` | what the diagram does not know, drawn rather than filled in |
| `image` | a full-width band, with no frame and no text; `height:` caps it |
| `note`, `zone` | secondary text |

A `panel` also accepts two images: `illus:` places it **next to** the text, `bg:` places it
**behind** as a watermark. The three names point to a file in `assets/props/`, without
its extension.

**`inconnu` is the only construct that states an absence, and that is why it
exists.** Without it, a diagram fills its holes silently and becomes a fiction that
looks sure: the reader can no longer tell what is established from what was assumed so
the drawing holds together. It is the rule that the rest of this work applies to code, where a
fault is reported instead of falling back to a default value. It carries a question
mark and not a cross: a cross says "this does not work", when what you want
to say is "this is not decided".

**The corollary applies to the prompt as to the YAML**: when a diagram is produced
from notes, ask to **mark what is missing rather than resolve it**. A diagram
that exposes the branch nobody decided on is worth more than a clean diagram.

**`columns` expects `of:`, never `items:`.** Another key raises an opaque `KeyError: 'of'`,
which says neither the block at fault nor what it expected. Panels, on the other hand, do take
`items:`, and that is precisely what makes you get it wrong.

**Quote every label that contains a comma.** In YAML flow style, `{card: Le tout, et
le reste}` is not a string: the comma separates two entries, so the label is
cut at the first separator and the end becomes a ghost key. No error is raised,
the text just appears truncated in the image. This trap got me **twice** on 2026-08-20:
"19 slugs, the profile picks" rendered as "19 slugs", then "Unknown name, nothing happens"
rendered as "Unknown name". Write `{card: "Le tout, et le reste"}`, or switch to block style.

**Also quote every plain value that contains " : ".** French puts a space before the
colon, so `banner: Un seul outil : ce que…` breaks the YAML ("mapping values are not
allowed here", 2026-09-25). And a flag like `show -json` gets split at the hyphen in
a narrow card: write a non-breaking space (U+00A0) AND a non-breaking hyphen
(U+2011) between "show" and "json". One without the other only moves the break.

**A ring without arrows is not a cycle.** It says SURROUNDINGS: nothing shows where to
start nor which way to turn, and the reader sees a list laid out in a circle.
`arrows: true` draws the oriented arcs between consecutive nodes and closes the loop on the
first one. `arrow_gap` sets the blank left on each side of each chip, as a
fraction of the angular step (0.28 by default): raise it if the labels are long, since
the width of a chip depends on its text and cannot be computed when drawing.

Node labels stay **short**: `.node` is `white-space: nowrap`, so a
sentence would make a chip wider than the circle. The detail goes into panels under
the ring, which gives the shape at the top and the completeness below.

The height is **never** to be given: the engine renders tall then crops the background. Guessing a
height cuts the bottom as soon as the content grows by one line.

### Mixing the two paths, and that is where the engine becomes beautiful

The engine cannot draw a character, generation cannot place a block to the
pixel nor guarantee a word. The three image attributes are what let each of them do
what the other misses: **generation provides the drawing, the engine keeps the exact
text and the computed layout.**

| Where | How | What it is for |
|---|---|---|
| next to the text | `illus:` on a `panel` | the layout generation picks on its own: the image accompanies instead of interrupting |
| behind the text | `bg:` on a `panel` | a watermark, never a solid background: the opacity lives in the theme |
| full width | `- type: image` with `src:` | a breath between two blocks, with no frame and no caption |

**An image that is named but missing does not break the render**, it is ignored with a
warning on standard error. That is what lets you write the structure first,
see it render, and pay for the generations afterwards, seeing exactly where they
are missing. Rendering empty silently would be the opposite fault.

**The condition for mixing is not technical.** An illustration generated outside the charte
clashes immediately next to a rough.js frame: two different strokes in the same image are
more noticeable than an entirely generated image. The prompt of a sheet therefore copies
`style.md` word for word and forbids any text, and those are the two conditions, not
precautions.

**What is already available is listed, not memorised**: `ls engine/assets/props`
gives the names usable as is in `illus:`, `bg:`, `prop:` and `src:`. A list
written here would drift from the very next sheet.

**And the ratio stays that of sheets: one generation per style, never one per
diagram.** Ten styles cost ten calls, then a hundred diagrams cost zero. Generating an
illustration for a single diagram means paying the price of generation without its benefit, and
you may as well generate everything.

**Assembling several generated images together, without the engine, is not worth it.** You lose
the exact text and the computed layout, that is, the only two things that
justified the assembly, and you are left gluing back by hand pieces that do not line
up. The only assembly that pays is the one that already exists: a sheet, cut up.

### The hybrid path: generated folds, text in SVG

**Offer it as soon as the text matters**: a diagram that will be printed, zoomed in a
deck, or where every word must be right. Built on 2026-09-24 on the infographic
"CLAUDE.md et settings", after three draws that each carried a mistake that editing
did not fix.

**The principle: the model no longer draws a single letter.** A component sheet
(next section) provides the illustrated objects, and `scripts/svg_hybride.py` lays out the
page and all the text as real SVG text. You get a `.svg`, a vector `.pdf` with embedded
fonts, and a `@2x.png`. Sharp text at every zoom, exact accents, and a
mistake is fixed in the script with no call at all.

```bash
# full example, to copy for a new diagram
exemples/hybride-precedence-claude-md.py ~/Desktop/mon-schema/hybride
```

The layout is computed, not guessed: each component lands at the script's
coordinates. That is what direct generation lacks, where you would have to measure afterwards where the
model placed its objects to fit the text to them.

**A red #E5484D object on a magenta background: `scripts/detourer-bord.py`, not `detourer-planche.py`.**
On 2026-11-01, the red stripes of a parking barrier were erased by
`detourer-planche.py`: its "magenta" hue also catches that red. `detourer-bord.py` only removes
the pixels close to the corner colour AND connected to the edge: a red enclosed in the object
stays. Usage: `detourer-bord.py planche.png <col> <lig> <colonnes> <lignes> out.png`.

**A pictogram that cuts a diagram line**: realistic, isometric, the
useful part (the bar of a barrier) across the line, and centred between the two boxes that
the line links, on the useful part and not on the image frame.

**Three traps, met on the first sheet** (`exemples/planche-origami.txt`):

- **OpenAI's "transparent" sheet carries halos.** Despite "no background", the
  model placed a semi-transparent coloured smoke around the objects (alpha 0.5 to 0.9), which
  makes a grey veil on a light background. Cut the low alpha before cutting up:
  `magick planche.png -channel A -level 30%,100% +channel planche-propre.png`. The soft
  shadows under the objects survive, the smoke disappears.
- **A tall object spills into the neighbouring cell.** The arrow and the question mark of the
  bottom row climbed into the top cells, and `slice-sheet.py` stuck their tip
  under two folders (376 px tall instead of 211). Check the dimensions after
  cutting: a cell clearly taller than its neighbours has picked up a piece from elsewhere.
  Recut: `magick x.png -crop x230+0+0 +repage -trim +repage x.png`.
  **The fix, measured on the second sheet** (`exemples/planche-origami-2.txt`, 2026-09-25):
  write in the prompt that each object fits in the central 70% of its cell, in width
  AND in height. Eight objects out of eight stayed in their cell, no recut. The same
  sentence forbids "glow, halo, coloured haze": the halo disappeared, the alpha threshold stays
  a safety net.
- **Stretching a fold flattens it.** Keep the component's proportions, or at most 20%
  distortion (`ratio="none"`): beyond that, the facets no longer look like paper.

**The components are not shipped with the skill**: they are generated images, to produce
once per style (section "Component sheets"). The hybrid examples expect for
example `origami-*` components in `engine/assets/props/`: generate the sheet from
`exemples/planche-origami.txt` (then `planche-origami-2.txt`), cut it with
`engine/slice-sheet.py` giving the names the example expects, then run the example. A
missing component is ignored with a warning, the rest renders. Textures (`Toile.texture`,
`Toile.motif`) follow the same rule, in `engine/assets/textures/`, from the prompts
`exemples/texture-*.txt`. `Toile.img(..., rotation=-90)` rotates a component: the down
arrow also serves as a right arrow.

**The canvas height is derived from the content, it is not guessed.** The engine crops its
background, the hybrid path does not: twice in a row on 2026-09-28, a height chosen by eye
left an empty band under the banner. Set `H` = bottom of the banner + 40, and write it as a
comment next to it.

**Wrap a card's text by measuring, not by counting characters.** `ImageFont.truetype(
"/System/Library/Fonts/Supplemental/ChalkboardSE.ttc", taille, index=2 si gras sinon 0).getlength()`
gives the real width; a `couper()` function adds words while they fit, and the
height of each card is computed from that wrapping: no overflow on the first render, on six
cards and a table of nine rows. In a narrow column, a chip keeps a single word
("décidé"): "décidé : on s'en passe" overflowed the column. For a process with several
actors, one colour per actor across the whole image (card banner, "la main" column of the
table, "Qui agit" legend) tells at a glance who has the ball.

**A correction loop that carries the message is drawn as a main element, never as a
discreet dotted line.** A dotted blue arrow under two cards passed for a detail. What worked:
a panel with a tinted background and a thick frame that encloses the steps concerned, two actor boxes under
the cards ("nous : on commente", "l'agent corrige") in the legend colours, thick solid
arrows (4.6 px) that climb back into the cards, and the rule as the underlined title of the panel.
Then a table of real examples (what the agent did, our remark, what changed) that
proves the loop. Trap: an arrow that enters a panel is drawn AFTER the panel
background, otherwise its tip goes under it.

**A charte is drawn without any call.** Blueprint, dashboard, metro,
Swiss and even risograph (inks in `mix-blend-mode:multiply`, grain through `feTurbulence`,
registration offset by redrawing the pink shape 5 px off) are made of shapes: a series
in these five styles only cost the comic strip sheet. Keep the call for styles that need drawn objects.

**A block title says what you learn, not what you see.** "Une session qui se remplit,
de gauche à droite" describes the drawing, and the reader already sees it. "Ce sont les
lectures de fichiers qui remplissent la fenêtre" gives the finding. Same rule for a note
under a title: it does not repeat the title, and it reads without knowing the source doc ("tokens
d'exemple tirés de la simulation" is incomprehensible for an outside reader).

**Never text in one bright colour on another bright colour.** Blue on fluorescent pink
hurts the eyes: the two colours vibrate against each other. Text goes on the paper or in paper colour on a dark flat area; the bright colour
stays for shapes and rules.

**A bold title followed by text goes in a single `<text>` with a `<tspan font-weight>`.**
Two texts placed side by side leave an uneven space, since the width of the bold cannot be
computed.

**For a series, hand the reading of each doc page to an agent**, asking it for the
exact quotes with their line number, then recheck the key points yourself with `sed -n`
before writing. Six pages read in parallel in two minutes, with no error found.

**Compare several styles on the same subject: one content, N skins.**
A script carries the content only once and a dictionary of
styles (colours, fonts, box material, background decor). Five renders with identical text
for zero calls, and a text fix carries over to all five at once. Always
show the result with `SendUserFile`, not only describe it.

**A "material" style is not drawn with lines.** The printed circuit board all in SVG (a few
random traces) looks basic next to the generated preview. The material (board, glass, paper)
comes from a generated texture with no component and no text (prompt in
`exemples/texture-circuit-fond.txt`), the
objects that carry text stay in SVG on top. On a busy texture, darken the background
(40% veil) and place the small labels on a dark chip.

**The metaphor dictates the layout, not the other way round.** A chip is square: the cascade of
horizontal bars of the other chartes made it a component from the 80s. The
circuit version has its own layout: a row of
QFP chips, trace buses attached to the pins (the `puce()` function returns their
positions), traces that run down at an angle towards the outcomes, vias at the end of traces. The
content stays imported from the common script, so the text does not diverge.

**A texture does not replace a diagram whose elements must connect.** The generated board
background had traces that ran under the chips without connecting to them: not credible.
Removed, then all the routing drawn from the real pins: plain board, thin pins
(3 px, not 9), one pin out of two leaves as a 1 px line towards a via, staggered vias, buses
between chips barely thicker than the pins. Keep the scales consistent with each other.

**For a modern board**: a light satin varnish (diagonal white gradient at
7% over the whole board, a 16% highlight at the top left of each package), no rows of
gold contacts of an expansion card (dated), and recent edge connectors named in
silkscreen on one line (SFP+ cage, USB-C, M.2 slot, RJ45 with LEDs, drawn in SVG with
a `metal` gradient), each with a few short traces that end on vias.

**A credible board also has its passives and its silkscreen**:
U, R, C, J, Y designators in white, silkscreened outline around each SMD, decoupling
capacitors at the foot of each chip, electrolytics and crystals in a free area. Place them
by hand in the gaps, then check at zoom that no flow label (oui, non) lands
on them.

**A security subject is judged on its technical depth.** A prompt injection told as a comic strip stays
technically basic. The version that holds up (defence-in-depth charte) gives the three
conditions of the attack, the real entry points (WebFetch, MCP result, repo files, `gh`),
five defence layers with what each one stops, and the limits acknowledged by the doc (sandbox
Bash only, TLS not inspected, domain too broad, `-p` mode, bypass). In concentric
ramparts, the text of each layer is wrapped to the width of its band (`textwrap`), and the
vertical inset must leave three lines per band.

**A comparison of security tools is arranged by control point, not by vendor.**
For security classifiers around an LLM:
four columns (input, content read, action, output) and, in each, the tools that look there.
A tool that does NOT look at a point is still drawn there, as a red dotted card
("angle mort : les content filters ne lisent pas toolResult"): that is the information a
table by vendor hides. A separate column says what none of them does, with figures from the doc.

**Choose the charte from the shape of the content.** A "pros / cons" comparison of
several options reads like a magazine test bench: the `editorial` charte
does better than the risograph, made for a poster, not for comparing. In a bullet list, an item fits
on one line: each line gets its "+" or its "−", a sentence cut in two becomes
two fake items.

**Beyond three options to compare, make a carousel, not an image.** Four "pros / cons"
columns in one image are hard to read. A carousel: portrait 1080x1350 (4:5), one idea per
slide, text of 30 px minimum, page number and "suite →", then a single multipage PDF
(`rsvg-convert -f pdf -o out.pdf a.svg b.svg …`), the format of a LinkedIn carousel. An
`assert` at the end of the slide checks that the bottom of the content does not touch the footer.

**"More infographic": the diagram first, the text after.** Same content, but each
slide opens on a drawing that shows the mechanism (for example as a
metro: a single line, branches whose return is a "résumé" dotted line, a lead
and peers at an interchange, a "script" depot that launches dozens of lines). The text
is imported from the editorial carousel so it does not diverge. A detail already said in a panel
does not need to be redrawn: it is what overlaps first.

**A theoretical subject is shown through a calculation, not a definition.** Carousel
"classifieurs": the base rate is seen on
a grid of 10,000 dots (10 red attacks, 100 gold false alarms), the adaptive attacker
on the curve 1 − 0.99ᴺ. A worked example is labelled "exemple de calcul" on the slide, so it does
not pass for a measurement. And reread the vocabulary: a title said "99 % de précision" for
a recall of 99%, when the slide was precisely showing a precision of 9%.

**A ranking of tools is measured on the day, and every measurement trap is stated.** Carousel
"frameworks d'agents": PyPI downloads
over 30 days (pypistats), npm over one week, stars through the GitHub API, all dated in the slide
footer. The two scales are not mixed (one Python slide, one JS slide). A log-log
stars / downloads scatter shows what a ranking hides (Strands: 8.7k stars
and 37M downloads; AutoGen: 61k and 0.4M). A "lire ces chiffres avec
prudence" slide says what they really count: transitive dependencies, CI, NuGet missing.
In a scatter plot, place the labels by hand (`dy` per name): two close points
always overlap with a fixed offset.

**"What it is for" is drawn before the figures.** The frameworks carousel as a test bench
(rankings, scatter plot) is not enough: it needs visuals, diagrams, and to say what
it is for. The version that holds up opens on what you write without the tool, gives a
diagram of the mechanism per family with a concrete example (expense report as a graph, watch note
as roles…), a "à quoi ça sert / le prendre si" block, a decision tree, and the figures
last. To explain a tool, the mechanism and the use come before the leaderboard.

**An N × M map never overlays two paths.** Each source leaves as a
bundle of M parallel tracks, each target receives N tracks, each pair has its vertical column.
In a bundle, the tracks going up turn from top to bottom and those going down from bottom to
top, so that none crosses its neighbour. Crossings stay, they are the message of the map; a
common trunk shared by several lines, on the other hand, reads as a bug.

**A carousel cover announces, it does not reveal.** A cover that shows the map
of slide 3 spoils the reveal. It carries instead an enamelled station plaque and the line chips, plus a question. Never
reuse as a cover the diagram that serves as the reveal further on.

**An animated "prez-style" deck is published as a Claude artifact**: an HTML page of 16:9 slides (arrow navigation, buttons,
dots, swipe, `#s3` to open a slide), charte carried over in CSS, photos generated in ONE MAI sheet then cut on the white gutters and
injected as data URIs (`{{nom}}` in the source), and SVG/JS animations instead of GIFs:
sharp at any zoom, light, and frozen if `prefers-reduced-motion`. Sizes in `cqw` (container
query) so the slide keeps its proportions; under 720 px, the slide stacks. The Playwright
browser refuses `file:`: at least check the syntax (`node --check`) before publishing.

**Assemble an artifact deck: `scripts/deck-artefact.py`.** The source carries `{{icone:aws/aws-lambda}}`,
`{{prop:…}}` or `{{fichier:…}}`, the script replaces them with data URIs; `--local` adds the
`<meta charset>` for the copy served to Playwright. An AWS or GitHub subject needs no
photo: the official icons placed in the SVG diagrams are enough, zero calls. Two traps seen
that day: an SVG `<text>` collapses leading spaces (a JSON loses its indentation), set
`style="white-space: pre"` on the monospace text; and links drawn after boxes
go OVER them, put them in a `<g>` created before the boxes.

**Take the doc's verb, not "casser".** "Ce qui casse le prompt
caching" is inaccurate. A cache is not broken, it is invalidated, or it misses. Use the
technical term of the source (invalidate, expire, fail) rather than a familiar image.

**An original technical deck is built on real outputs** (2026-10-10, decks "Lire un
plan Terraform" and "terraform test"): an agent ran Terraform locally, without cloud
(`terraform_data`, `random`, `local`), and every plan excerpt of the slides is copied from its output.
That brought out two findings absent from the doc (secret in clear text in `terraform_data.output`,
`# forces replacement` missing for `terraform_data`). **Turn off the ligatures of the mono font**:
JetBrains Mono shows `->` as an arrow and `<=` as `≤`, so a "real" plan that no longer is.
`code, pre, svg text { font-variant-ligatures: none; font-feature-settings: "liga" 0, "calt" 0; }`.
**The Playwright browser is shared with the agents**: do not check a deck while an
agent reads the doc in the same browser, the check lands on its page.

**Several decks at once: one agent per deck, without a browser, then I check** (2026-10-10,
wheel, SigV4, SSM, AccessDenied, CRLF). Each agent receives the format (copy
an already approved deck), the charte, the writing rules and the ban on opening
Playwright; it returns the file, the facts with their source and what it could not check. The
check is then done deck by deck, in a single browser. To measure a slide,
toggle `hidden` on the `.slide` elements (the hash does not change the slide). Three faults came back
several times. First, a long command in a card is split at the hyphen: `-` at the end
of a line, `-target` at the start of the next. Wrap each argument in
`<span class="nw">` (`white-space: nowrap`). Next, a long path sticks out of the card: shorten it
with `…`. Finally, an SVG label placed on the edge of a frame must be moved into the empty space.

**Check eight decks without spending the day on it: three tools in `scripts/`** (2026-10-12, D state,
OOM, PMTUD, ports, CAN, LoRa, Modbus, Lambda). Serve the local copies (`python3 -m http.server`),
then per deck: `deck-mesure.js` loaded by `fetch` then `eval` in `browser_evaluate` (`mesure()`
lists the overflows, `montre(n)` shows a slide); `deck-captures.js` launched by
`browser_run_code_unsafe` with `filename` (the file must be under the repo, for example
`.playwright-mcp/`, otherwise "outside allowed roots"), which captures each slide at 1300 and 400 px;
`deck-planche.py <nom> 1300|400` which makes a contact sheet of them to read at once, then zoom
(Pillow `crop`) on what looks doubtful. The measurement says 0 faults on all eight: the real faults
were all in the SVGs, which only the contact sheet shows. Those that came back: two axis labels
that touch at the end of the scale (60999 against 65535), a label placed on a frame or a
resistor, a tag wider than its bar, animated bytes that go out of the SVG
(`.visuel svg { overflow: hidden; }`). Before fixing a bar that is too short or a missing figure,
read the `boucle()`: the capture often lands in the middle of the animation. On the agents' side: Docker Desktop
(linuxkit) has neither `vcan` nor PF_CAN, refuses SysRq, and its `dmesg` is shared, so emptied by a neighbouring
agent; say it in the instructions.

**Faults that come back on a series of decks, to ask the agents about:**

- **A `meta.yaml` file breaks a build** when a description contains " : " (space before the
  colon in French): always put `title` and `description` in quotes.
- **An `h2` title is `nowrap`**: beyond about 55 characters at 1280 px, it sticks out of the card.
- **The title or the diagram contradicts the figures**: "jamais" for 1 disagreement out of 30, "quatre"
  in the title against "3" in the diagram. Reread each title against the card and the output of its
  slide.
- **An animated dot passes over a text**: draw the dots before the boxes, which hide them.
- **An SVG label centred on a moving `x`** goes out at the left edge: `Math.max(x, getComputedTextLength() / 2)`.
- **A space before a unit (`µs`) breaks the line**: non-breaking space (U+00A0). In Perl, write
  the character as `\x{00B5}` with `-CSD`, otherwise the literal matches nothing, with no error.
- **A deck never cites a file the reader cannot open.** If a test bench
  serves as proof, publish it in a public repo and put the link in the slide footer.
- **A test bench has the article's date**: tool versions, Docker images (by digest),
  packages, all released before that date. Never `faketime` to match the date: an artificially
  dated output is a fake output. The deck always follows the bench.
- **A deduced fact with no official text is removed**, it is not kept in the hope that it is true.
- **The outputs of the agent's scripts are in the page's language**: an `--en` option in the
  script, rerun. Third-party tool outputs and data stay identical.

**CRITICAL: when the deck is in French, proofreading the French is a blocking step, done by me, BEFORE any capture, any
translation and any PR proposal.** A quick pass is not enough: a second pass always finds
as many phrasings as the first.

The method, with no exception:

1. `scripts/deck-textes.py <deck.src.html>` outputs all the visible text, cards AND SVG labels of the JS.
2. **First pass, sentence by sentence**: for each title, card, caption, ask yourself "would a French
   SysOps say it like that out loud, to a colleague?". If the answer is not a clear yes,
   rewrite. A title states the fact as in speech ("Interdit de chiffrer sur les bandes amateur", not
   "Sur l'air, rien ne doit masquer le sens").
3. **Second pass, with the list of patterns below**, searching for each one in the whole text.
4. Fix through a replacement table that fails if a text is missing (titles carry
   `&nbsp;:`; never perl with literal accents, it breaks UTF-8; Python only).
5. Only start the captures and the translations after that. The agents' instructions ask for the same proofreading,
   but it does not replace mine: it is not delegated.
6. In the message that proposes the PR, say how many phrasings were reworked, with two or three
   before / after examples.

The French patterns to look for:

- **The trade term, not a paraphrase**: onde directe / onde réfléchie (not "onde aller /
  retour"), partie imaginaire (not "partie en j"), le classifieur renvoie un score (not "rend"),
  taguée (not "balisée"), page piégée (not "hostile"), le fallback (not "le repli").
- **Calques from English**: "la route qui gagne", "dit qui détient quoi", "un réseau entier de
  l'Internet", "un choix produit", "actions trop zélées", "les classifieurs qui gardent un LLM",
  "Bedrock ne lit pas les tools" (n'analyse pas les échanges avec les outils), "vues par l'étape 1"
  (analysées par).
- **Vague or familiar images**: "suit la même pente" (va dans le même sens), "toute la bande
  passe" (le ROS reste bon sur toute la bande), "il arrive trop tard" (state the fact: il ne rattrape
  plus le bruit du câble), "en vrai" (en pratique), "par petits bouts" (petit à petit), "pèse
  plus" (perd plus).
- **Articles and agreements**: "derrière du NAT" (un NAT), "radians … inclinées" (inclinés), "la même
  antenne" when it is "une même antenne".
- **Weak verbs**: "servent de retour au courant" (assurent le retour du courant), "reçoit le
  coax" (est relié au coax), "ne compte pas" (ne prend pas en compte), "on trouverait" (une
  interpolation donnerait).
- **Ambiguities**: "face à une droite" when "droite" can be a right-hand circular (write
  "linéaire"); "Rien entre deux sens contraires" (deux sens contraires ne se captent pas).
- **Register**: no "vous" imperative ("Soignez le câble") in an impersonal deck;
  write "Mieux vaut soigner le câble".
Two faults seen only at capture: an SVG `path` without `fill: 'none'` is filled in black
(solid triangle on a path). A hyphenated acronym (ADS-B) is split at the end of a line in an h1:
non-breaking hyphen U+2011. Translations are started after the proofreading and the capture
fixes, not before.

**A deck that explains a mechanism is built around ONE example followed end to end.**
A hard-to-understand version opened on the threshold, stacked three
cards of products and figures per slide, used "étape 1", "sonde linéaire", "k essais",
"fallback" without defining them, and drifted onto model robustness. The clear version follows a booby-trapped web page
that gets a `curl -d @~/.aws/credentials` prepared: cover = the attack, then what the tool is (a
score on three texts, one of them a false positive), where it sits (the example replayed at the four points), the
threshold, the false alarms, the two stages, the products × points table, takeaways. One idea per slide,
two or three cards at most, each term defined at its first appearance, no calculation file name
in the slide footer ("Exemple de calcul, pas une mesure" is enough). Captures are done in
`reducedMotion: 'reduce'` (final state of each animation) so as not to land in the middle of an animation. Between
French quotes, `«&nbsp;` and `&nbsp;»`, otherwise « stays alone at the end of the line.
To capture an intermediate state of an animation with several cases (2026-10-14), wait for a text
specific to the case and capture in the same `browser_run_code_unsafe`: `page.waitForFunction(() =>
svg.textContent.includes('…'))` then `locator.screenshot()`. A `browser_evaluate` followed by a
`browser_take_screenshot` already lands on the next case. An LLM security subject must also show what
the provider does on the API side (in-house classifiers, `stop_reason: "refusal"`) and say whom it protects.
In a table, a product fits on a single row, even if it has several detectors: the detail
goes in a card next to it (a brace over two rows does not work either). A cell that is neither yes nor no carries the doc's verb, not a vague word
like "ignoré exprès".

**A real output is copied identically, without cutting or shortening it.** An `ERROR` line cut in two, a `cryptography-…` in place of the full
name, a tab of `ls-files --eol` replaced by spaces, a shortened command:
the reader who replays the command does not find what they see. What overflows is handled in
the display, not in the text. Keep `overflow-x: auto` on a secondary block. Put
`white-space: pre-wrap` on the block that carries the message of the slide (the warnings of
`git add`), so that it reads without scrolling. An explanation comment, on the other hand, can take two
lines. In a card's `<code>`, a function name that is too long wraps with
`white-space: normal; overflow-wrap: anywhere`, the base rule setting code to `nowrap`.

**A sorting animation is drawn with a concrete metaphor, and the result stays visible**:
a funnel then an abstract arm are not understood as a classifier. What works: a marshalling yard, with wagons on rails
with sleepers, a switch whose blade flips, and the classifier as the signal box. The
wagons park in their track instead of disappearing, and a counter under each track says what
to take away (false positives at the top, false negatives at the bottom). No vague
label like "Sorties": name the emitter ("Agent") and what it emits.

**A generated photo can carry a logo despite the ban** (2026-10-08: a brand swoosh
on a jersey, sheet `photos-agent-infra-2`). Look at each cut-out cell at full size, and
crop (`crop` with a margin) rather than regenerate.

**An artifact deck is checked before publication, not after** (2026-10-07): the HITL deck published
without looking cost seven round trips on overlaps. Serve the folder locally
(`python3 -m http.server <port> --bind 127.0.0.1` in the background, Playwright refuses `file:`),
in a copy prefixed with `<meta charset="utf-8">` (the artifact skeleton adds it, the local
copy does not: without it, accents come out as mojibake), reload with `?v=N` (the hash alone
keeps the old version), then capture each slide at 1300 px AND at 400 px:
`document.documentElement.scrollWidth` must equal `innerWidth`, and no `.txt` card must
have `scrollHeight > clientHeight`. The `h2` title is `nowrap`: also test `h.scrollWidth > h.clientWidth` (a 60-character title sticks out of the frame, seen on 2026-10-07). Run these tests on all the slides at once, by toggling `hidden` in a `browser_evaluate`. Also read the console: all the animations live in a single `<script>`, so an error in one block (a `const` variable redeclared in the same closure, seen on 2026-10-07) empties ALL the diagrams, cover included. Name the variables of an animation block explicitly, never `p`, `q`, `a` on top of those already taken. An animated dot passes UNDER the boxes (created before them), not
over their text. The technical facts of a Claude Code deck are checked by a
`claude-code-guide` agent against the doc of the day, before writing.

**A "long guide" is the other artifact form**:
a reference page that scrolls, sticky table of contents on the left (collapses into `<details>` under 980 px),
inline SVG diagrams whose colours come from the CSS tokens (so right in dark theme),
tabs to compare example files, "Copier" buttons on commands. Offer this
format as soon as the request says "détaillé". Playwright captures are only written under the repo
(`.playwright-mcp/`), not in the scratchpad: put the checks there, then reread them.
Examples presented as "taken from the doc" are copied from the doc, not from memory.
To illustrate a plain guide: a MAI sheet of six objects in royal blue line art on a magenta background,
cut out with `--agrandir`, renders cleanly on a light AND a dark background. Embedded as WebP data URIs:
30 KB each.

**A colour carries one meaning, and only one, across the whole slide**: coloured
tags under a title ("headless" in blue, "garde-fous" in orange) read as linked to the
diagram elements of the same colour. A decorative tag stays neutral (grey), or takes
exactly the colour of the element it points to.

**Independent variants are not linked by a line**: workstation, CI and platform linked with a dot that left from the laptop
read as "on pilote la plateforme depuis son poste". Three separate columns, each
with its own trigger above it, say "trois façons de lancer". A line between two
boxes always asserts a flow, and the text must avoid "d'abord… puis…" for the same reason.

**Write acronyms in full in a visual, and speak like the audience**:
"OTel" is not understood, write "OpenTelemetry". For a DevOps audience, "ce qui casse,
et la parade" sounds wrong: say "risques" and "mitigations".

**A general-audience deck names no tool that is not its subject**: neither GitHub, issue,
`@claude`, Jira, Terraform, npm, nor even "CI", "PR" or "ticket" (vocabulary of a trade,
not of its audience: write "document", "message", "données mises à jour", "proposition à
valider", "événement", "automatisation", "déploiement en prod", "registre de paquets").
What stays: the names of the subject itself and what the user asked for by name. Before
publishing, search for these words in the whole source at once (`re.findall`), not slide by slide.

**A trade-off is stated both ways.** "Plus on délègue, moins on voit, et plus ça
coûte" was read as "de plus en plus négatif" (2026-09-30): the sentence only gave the
loss. "Plus on délègue, plus on va loin, en échange de visibilité et de tokens" states the gain
and its price.

**A credible metro map has its grammar**: station names, parallel lines on
a common trunk that split into branches (2a, 2b…) like an RER, a white circle with an outline placed on
the line for a simple station (a small tick gets lost next to a thick line), a white
capsule outlined in black for an interchange, a line chip at the terminus, angles at
45° only. The useful tools: an offset polyline with mitred joins, a bundle, a stop,
a capsule, a terminus. Branches that leave the trunk at the same point stack their
diagonals: make them leave one after the other.

Distinct actors (subagents) are **distinct lines**, each with its colour and its
chip, that leave from a large interchange; a bundle of shades of the same colour that
twists is unreadable. The bundle is reserved for a trunk that is really shared. On a map, aligned
stations read as a **sequence of steps**: do not align several of them to say
"many" or "in parallel". Parallelism is drawn as lines side by side. The colours
can be those of the Paris metro (1 `#FFCD00`, 2 `#003CA6`, 3 `#837902`, 4 `#CF009E`, 7
`#FA9ABA`, 11 `#704B1C`, 14 `#62259D`…), with black text on the yellow of line 1. An indicator
that has its own meaning (a green, amber, red gauge) keeps its colours, not that of the line.

For a network of actors that talk to each other, draw a **real map**, not a left-to-right
flow: a central hub, one line per actor that leaves it in its direction, turns at a right angle
and crosses a neighbouring line; each crossing is a named interchange where two actors
talk. Better still, **trace a real geography**: the real interchanges carry the
meaning (the big central station = the lead), the real stations in grey give credibility.
Place the stations according to their real position (a dictionary of coordinates), draw all
the lines at the same thin thickness (7 px on a 1080 slide), round the bends (quadratic
Bézier at each vertex), small white circles outlined in black for the interchanges,
names in 14 px. Place the names through a calculation (8 positions × 3 distances, cost = overlapped names
× 200 + covered line points) rather than by hand, and place the story's markers before
the names, otherwise they hide some.

**Paths are not traced by eye**: joining recorded stations with straight lines loses
all the curves. Extract them from the image of a map: mask per line colour (colours
measured on the image, not the official codes), then weighted shortest path from one station to the
next (1 on the colour, 25 off the colour), simplified by Ramer-Douglas-Peucker. Check by
overlaying the paths on the image before using them. Trap: an image seen scaled down skews the
recorded coordinates. The text under a map stays short: three labels and 3 + / 3 − of
a few words.

**The metro suits a mandatory crossing point.** For MCP gateways: without a gateway, one line per agent × server pair
(12 lines); with one, a large interchange crossed by 7 lines. Here a sequence of aligned
stations is right, since the controls really happen one after the other (auth, allowlist,
policy, rate limit, credentials, audit). The limits as incident signs (yellow triangle), the
choice as blue direction signs. A multiline text placed next to a title is centred
on its y: shift it by (lines − 1) × half line height, otherwise its first line climbs onto the title.

**Choose the metaphor from what the subject tells.** After a dozen rounds on a
metro map for "seul ou à plusieurs agents", the metro turned out to be a poor fit: the subject is the organisation of a team (who does, who decides, what
comes back), not a journey. A kitchen brigade says it at once (cook alone, commis who
bring back the finished dish, brigade that talks at the pass, central kitchen and its recipe card):
manuel-vintage charte, a sheet of ten utensils.
Ask yourself the metaphor question before polishing its details.

**Give the paper a lived-in feel: a texture underneath, the same on top in multiply.** For
"worn" kitchen cards: a generated texture (coffee rings, finger marks, folds, with no text at all), placed
under the content, then placed again on top in `mix-blend-mode:multiply` at 25%: the stains pass
over the ink as on a real card. Lighten and desaturate the texture first
(`magick … -modulate 107,55 -fill '#F4EEE0' -colorize 25%`): the patina must show without costing
readability.

**Never the same stains from one page to the next.** Flipping a stained texture is not enough, you
recognise the stains. Method: a clean paper (grain and folds only, prompt
`exemples/texture-papier-propre.txt`) plus a sheet of separate stains on a white background,
cut up then placed in multiply mode (the white disappears). Each page draws 4 to 7 stains, with
random position, rotation, size and intensity, seed = page number: reproducible, never
identical. Two calls for an infinity of pages.

The state of the paper follows the same rule, all in SVG: tint drawn among five, 1 to 3 folds (a
**soft band**: perpendicular 36 px gradient, shadow on one side, highlight on the other, never a
line), blunted corners (radius drawn between 9 and 26 px, irregular edges through a filtered
`feDisplacementMap` mask, **limited to the corner square**: applied to the whole page, the render goes from 25 s
to more than 2 min), at most one dog-eared corner, on one card out of two, small (28 to 48 px). Transparent background
(Toile `fond="none"`), the dog-eared corner cut out of the sheet's mask, a textured flap cut
by `clipPath` (light gradient at the fold and dark at the tip, Bézier sides, blunted tip, corners
of the hole rounded by `stroke-linejoin="round"`). A plain triangle looks crude, so does a pointed corner.
**The carousel PDF is built from the @2x PNGs**: some PDF readers render transparent gradients placed
under a mask as solid flat areas, while the PNGs are right. At the bottom, the
dog-eared corners stay small so as not to cut the footer.

**An SVG marker grows with the stroke width.** On a 7 px track, the default
tip (`markerUnits="strokeWidth"`) becomes huge: declare `markerUnits="userSpaceOnUse"`.

Three full examples, to copy: `exemples/hybride-precedence-claude-md.py` (table with a
tree), `exemples/hybride-extensions-qui-fait-quoi.py` (table with icons) and
`exemples/hybride-extensions-quand-choisir.py` ("si… alors" list). The last two
form a pair: when a subject mixes "what it is" and "when to choose it", make two
images of it rather than one. Once the origami sheet is generated and cut up, every future
origami infographic reuses its components with no new call.

**A table of crosses ("without / with", "can / cannot") goes straight to hybrid.**
On 2026-09-26, a twelve-row table with two columns of symbols, main-levee charte, gave
on MAI two unusable draws: rows in gibberish, rows gone, and
above all inverted check marks. In this type of image, the symbol IS the information: a single
wrong one makes it a lie. `exemples/hybride-tableau-croix.py` does it with no call at all: cream
background, slightly shaky felt-pen strokes (fixed seed), crosses and check marks drawn in SVG,
system handwritten font. For another subject, only change its constants at the top.
It also handles section dividers and a third symbol, "en partie".

**Check each cross in the code before drawing it.** The same day, four rows
were going to carry a cross under the existing tool although it did part of it (a cap
on turns, a per-repo audit that opens issues, terraform-docs after each edit): an
agent's report had missed it, a `grep` in the repo showed it. A wrong cross
is the first thing a reader who knows the tool notices, and it discredits the whole
table. Hence the "en partie" symbol, with its legend.

**`Chalkboard SE` sets its baseline lower than a normal font.** With a
baseline at 65% of the cell height, the text looked stuck to the bottom; it needs about
52% (y + 27 for a 52 px cell at size 24). Reread at zoom the alignment of the text with
the symbols of the same row, not only the spelling. Same remark for a
title underline: place it under the descenders (g, p, q), not under the baseline.

### Writing a theme

A theme is **a CSS file**, and optionally **a script with the same name**. Nothing else.

- `themes/notebook.css` + `themes/notebook.js`: the hand-drawn line. The script
  redraws the edges with **rough.js** after layout, with one seed per shape,
  so two renders are identical. A CSS `border` is too regular, that is what gives away
  the machine render.
- `themes/blueprint.css`: technical drawing, grid background, monospace. No script.
- `themes/affiche.css`: the printed headline and the handwritten annotation. No script.

**What `affiche` brings that the other two lacked: two scripts that contrast.**
A very large condensed bold for the headline, a thin handwriting for what comments.
`notebook` writes everything in the same hand, which gives a notebook; a poster always has two
voices, the printed and the annotated, and it is that contrast that makes it read from afar.

Two colours and not one more, a dark navy and a bright blue. The pastel flat fills of
`notebook` dilute attention on a white background: here the accent only colours a rule and an
underline, so it carries. And a discreet drop shadow under the cards, which sets them on the
page instead of drawing them inside it: that is what a pure line render lacks most.

**Choose the theme by reading distance.** `notebook` for a document read
sitting down, `blueprint` for a technical drawing, `affiche` for what must catch the eye from afar,
that is, a share or a presentation.

Logos come from `assets/logos/*.svg` (simple-icons, monochrome): the **shape** is
the real one, the **colour** is set by the theme through `currentColor`. A dark theme therefore
shows them in its own palette without the YAML changing.

**Write a third, very different theme before believing the engine is finished.** The second one
was enough to bring out a hidden assumption: the cropping assumed a plain background, and the grid
background of `blueprint` made it ineffective, with an image three-quarters empty.

### Architecture diagrams: official icons, never drawn

**An illustrated architecture diagram goes through `exemples/hybride-architecture.py`, not through MAI.**
An architecture diagram lives on its
service icons, and the model never draws a correct logo. The
"architecture-icones" charte fits in this script: page `#F4F6F8`, white cards with a navy
edge, Corporate Blue palette (`#2C3E50`, `#3498DB` for arrows, `#1ABC9C` for
human approvals, `#95A5A6` for simple links), orange `#F39C12` dotted for
what is not decided. Exact text, instant render, no call.

The icons live in `engine/assets/icones/`, **not shipped with the skill** (vendor
licences): `engine/assets/icones/README.md` says where to download each pack. `azure/` (Azure
Public Service Icons), `aws/` (AWS Architecture Icons 64 px, light variant), `marques/`
(monochrome simple-icons, official colour in a `couleurs.json` to write, `{"github": "#181717"}`). `Toile.icone("azure/key-vaults", x, y,
taille)` places them; `ls engine/assets/icones/azure | grep -i vault` finds them.

**Choose the icon for what the card says, not for the word it contains.** A card
"Aucun secret durable" first had the Key Vault icon: it said the opposite of the
text. A service icon asserts the presence of that service.

**Some files of the `aws/` pack may not be SVGs**: unzipped on macOS, some `arch-*`
and some `res-*` are macOS AppleDouble headers (`file -b` answers "AppleDouble
encoded Macintosh file"), so an empty image once embedded. Take the name without prefix
(`aws/aws-lambda.svg`, `aws/amazon-simple-queue-service.svg`) and check with `file -b` before
embedding. `scripts/deck-artefact.py` replaces the `{{icone:aws/…}}` of an HTML deck with
data URIs and refuses a file it cannot find.

Azure and AWS icons keep their original colours, never recoloured: that is what
makes them recognisable. Wiz does not exist in simple-icons.

### An AWS or Azure subject: the official pictograms, otherwise a composed tile

On a cloud subject, prefer pictograms that look like those of AWS or Azure to generic
isometric objects. Take the official icon
(`engine/assets/icones/aws/`, `azure/`) when it exists. Otherwise, for AWS,
`Toile.icone_composee(glyphe, x, y, taille, fond)`: a square of the category colour
(`#01A88D` Machine Learning, `#E7157B` Management, `#DD344C` Security, `#ED7100` Compute) and a
generic glyph from the same pack (`server`, `gear`, `credentials`, `database`, `firewall`,
`metrics`, `folders`, `toolkit`, `sdk`, `internet-alt1`…) turned white. It is the drawing
of the official icons, with no generation call. Keep the untiled generic glyphs
(`client`, `toolkit`, `document`) for what is not an AWS service: the app, a tool.

### Component sheets, the third path

**An all-or-nothing cut-out is crude**: staircase
edges, wine-coloured fringe from the shadow, 275 px objects enlarged. `detourer-planche.py --agrandir`
upscales the sheet x4 with Real-ESRGAN (Upscayl) before any calculation, gives a SOFT alpha on the
normalised magenta hue ((R+B)/2 − G) / max(R,B), which also recognises the darker drop shadow,
then decontaminates the edge colour. Then place each object with a soft shadow
(`feDropShadow`), otherwise it floats above its slab.

**`scripts/detourer-planche.py` does the whole cut-out of a MAI sheet with a magenta background** (2026-10-06):
background measured at the four corners, background removed only if it touches the edge of the image (a peach
shadow close to magenta, enclosed in the object, made a hole in the clay brain), neighbouring fragments
removed, pinkish fringe neutralised. `--garder` for an object in several pieces.

**Sheet with a dark line (a "flat vector" style): `scripts/detourer-propre.py`, not
`detourer-planche.py`.** On a slate grey
line, `detourer-planche.py` left a pale green fringe around each object: the blur
of the edge mixes line and magenta plus green noise, and removing the magenta keeps the green. The
new script finds the background with the key `min(R, B) - G`, projects each edge pixel onto
the background → line colour axis (alpha = projection, colour = line), and cuts per object
(OpenCV connected components) because an illustration sometimes spills into the neighbouring cell.
`detourer-propre.py planche.png 3 2 dossier nom1,…,nom6 360` outputs WebPs. Two failed attempts not
to repeat: alpha by distance to the background (dark lines half transparent, amber with holes), and
line colour taken as a median near the edge (purple fringe: take the most frequent dark hue
in the core). Check at 400% zoom on white, and clear the cache of the checking
browser (`Network.clearBrowserCache` through CDP) before recapturing, otherwise it shows
the old image.

**When `AZURE_API_KEY` is set, stay on MAI, unless the user says otherwise.** The
transparency, which MAI ignores, is obtained another way: ask for a plain magenta `#FF00FF` background
(a colour absent from the palettes), then cut it out with magick (see below). Do not switch
to `--backend openai` on your own: that reflex is what blocked a session without
`OPENAI_API_KEY`. The blocks below that impose `--backend openai` date from before this rule.

Measured on 2026-10-01 on a sheet of 20 isometric objects (5x4, 1376x768, same style as
`exemples/planche-iso-sujets.txt`):
MAI held the 20 cells without text, but rendered the "#FF00FF" as a dark magenta `srgb(151,25,91)`.
Never cut out on the requested colour: measure it first (`magick planche.png -format
"%[pixel:p{5,5}]" info:`), then `-fuzz 14% -fill none -draw "color 2,2 floodfill"`, `-fuzz 12%
-transparent <couleur mesurée>` and a one-pixel alpha erosion. After `slice-sheet.py`,
fragments of the neighbouring cells remain (9 sprites out of 20): keep only the largest shape, except
the pieces of a single object. A barrier with two posts lost its right post at the first
cleanup: check the contact sheet, and recut without cleanup an object in several pieces.

The engine draws shapes, not characters. A sheet is what brings them to it:
**a single generation** produces a set of objects drawn on a transparent background, then cut
into separate files and reused indefinitely, in all diagrams and all
themes.

One generation per style, never one per diagram. That ratio is what makes the model call
pay off: ten styles cost ten calls, then a hundred diagrams cost zero.

```bash
# 1. Generate the sheet, transparent background mandatory.
#    --backend openai is NOT optional here: MAI silently ignores --background and
#    would render an opaque sheet, so components that compose with nothing.
mkdir -p engine/assets/planches engine/assets/props
scripts/openai-image.py generate --prompt-file exemples/planche-<sujet>.txt \
  --out engine/assets/planches/<sujet>.png \
  --backend openai \
  --size 1536x1024 --quality high --background transparent --output-format png

# 2. Cut it up, one file per cell
engine/slice-sheet.py engine/assets/planches/<sujet>.png \
  --colonnes 3 --lignes 2 --out engine/assets/props \
  --noms "event,gatekeeper,writer,draft-pr,harness,no-github"
```

**The prompt of a sheet forbids any text**, in so many words and several times. Text
is the model's weakness, and a component that carries a truncated label is
unusable: labels live in the YAML, never in the image.

The cutting crops each cell on its **alpha channel** and not on its edges: the model does not
centre its objects to the pixel, and cutting into equal parts would leave uneven
margins.

### When to use this skill, and when NOT to use it

**Use** it for an illustration meant for humans: before/after comparison, chain
of steps, teaching diagram, presentation or article visual.

**DO NOT use** it for a technical diagram in a Markdown file: architecture,
sequence, states, ER, flowchart. For those, Mermaid (or the diagram tool the project
imposes) takes precedence. A technical diagram must stay
editable and versionable; an infographic is not.

The test that separates the two: **will it need to be fixed line by line in six
months?** If yes, it is Mermaid.

### The second test: keep the diagram, or throw it away

The previous test chooses the tool. This one decides whether what you just produced deserves
to exist. Three questions, and at least one must find an answer:

1. **what do I see now that was hard to notice in the paragraph?**
2. **which decision, sequence, relation or trade-off becomes explicit?**
3. **what remains assumed, missing or uncertain?**

If none answers, it is decoration, and a decorative image costs attention
and gives nothing back.

The third question is the one people forget, and it is the one `inconnu` is there to answer:
a diagram that cannot show its own hole reads as a certainty.

**The real shortcut is not asking for an image, it is changing the shape of the
problem.** A paragraph hides a missing step; a drawn sequence cannot.
First decide what you need to see (a sequence, a hierarchy, a
trade-off, a causality, a decision), and only then how to draw it.

**On a technical subject, check the facts at the source before writing the content.** An
infographic reads as a reference and is shared without its context. For "CLAUDE.md et
settings" (2026-09-24), the official doc, read by a `claude-code-guide` agent in
parallel with the question about the charte, corrected three misconceptions: no rule
settles between two contradictory CLAUDE.md files, settings.json is not searched for in the
parent directories, and AGENTS.md is ignored as soon as a CLAUDE.md exists above it. Give
the user the URL of the doc with the result. **Reread the page yourself before delivering**, even when an agent has already
read it: the summary of AGENTS.md was right but incomplete (it left out that `~/.claude/CLAUDE.md`
does not block AGENTS.md, and the limit of Bedrock sessions before v2.1.281). The raw page
is read with `curl -sL <url>.md` then `grep`, without going through a summary.

**Make the diagram early, while it can still contradict the plan.** Produced at the end, it only
illustrates what is already frozen.

### What you need before you start

**Tools.** Python 3.10 or later. `scripts/openai-image.py`, `deck.sh` and `galerie.py`
only use the standard library. The rest has its dependencies, listed in
`requirements.txt` (`python3 -m pip install -r $S/requirements.txt`):

| Tool | Used for |
|---|---|
| `rsvg-convert` (librsvg) | hybrid path: PDF and PNG export |
| ImageMagick 7 (`magick`) | zooms, contact sheets, cut-out |
| Pillow, numpy | cutting up and cutting out sheets |
| opencv-python | `detourer-propre.py` |
| PyYAML + `chromium` in the `PATH` | the `engine/render.py` engine only |
| Upscayl (optional) | upscale an approved image |
| a driven browser (optional) | check an HTML deck (Playwright MCP) |

The fonts mentioned (Chalkboard SE, Avenir Next, `/System/Library/Fonts` paths) are those of
macOS: on another system, use an equivalent font.

**What is not provided**: the generated components (`engine/assets/props/`, `planches/`,
`textures/`) and the vendor icons (`engine/assets/icones/`). The former are generated with the
prompts in `exemples/`, the latter are downloaded (see `engine/assets/icones/README.md`).

**Two backends, and `AZURE_API_KEY` wins.** If this variable is set, the script goes
on its own to Azure MAI (`MAI-Image-2.6-Flash` by default). Otherwise it falls back to
`OPENAI_API_KEY` and `gpt-image-2`. `--backend azure|openai` forces it when you want to
compare the two.

Never display a key, never write it in a file of the repo, never
pass it as a command-line argument: only the environment variable is accepted.

| Variable | Role |
|---|---|
| `AZURE_API_KEY` | key of the Azure AI Foundry resource; its presence selects MAI |
| `AZURE_IMAGE_ENDPOINT` | mandatory with MAI: `https://<ressource>.services.ai.azure.com/mai/v1` |
| `AZURE_IMAGE_MODEL` | optional: name of the MAI deployment, `MAI-Image-2.6-Flash` by default |
| `OPENAI_API_KEY` | fallback, `gpt-image-2`; needed for a sheet with a transparent background |

```bash
export AZURE_API_KEY='...'
export AZURE_IMAGE_ENDPOINT='https://<ressource>.services.ai.azure.com/mai/v1'
export OPENAI_API_KEY='sk-...'
```

`scripts/setup-key.sh` (macOS) stores `OPENAI_API_KEY` in the Keychain with masked input and
adds to `~/.zshrc` the line that reads it back. To be run by the user themselves.

**Why MAI first.** Compared with `gpt-image-2` on 2026-09-08 on the same infographic, word
for word: text just as right, page better filled, sharper icons. It obeys
instructions that gpt-image-2 drops, notably "le personnage ne touche aucune
carte". The other way round, it more often ignores numbered margins and relative
sizes.

**What MAI cannot do**, measured on the API and not documented on the Microsoft side:

- **It caps at 1056768 pixels and requires 768 px minimum per side.** A 1536x1024 is
  refused; the script converts it to 1248x832 and says so on stderr. The most stretched ratio
  possible is therefore 1376x768, which just covers 16:9. No slide 1792
  wide.
- **`--quality`, `--background` and `--output-format` are accepted then silently
  ignored.** The script warns on stderr rather than letting you believe they took effect.
  A component sheet with a transparent background therefore remains a job for `--backend
  openai`.
- **`-n` is ignored too**: the script calls the API again as many times as requested.
- **`--mask` does not exist.** The script refuses and points to `--backend openai`.

**A brand name in the prompt can get the image blocked.** On 2026-09-24, the
`guide-ace` charte got four times in a row an `HTTP 400: Response content blocked by label
'DallEBlockList'`, because of the single word "Helvetica". The refusal is stable, retrying is
useless. Describe the font ("Swiss neo-grotesque") instead of naming it, and the same for
any product or company name.

**A `Profanity` refusal can come from the combination, not from a word.** On 2026-09-24, the
six-step loop on `/infographie` (`vitrail` charte) got three times in a row `HTTP 400:
Response content blocked by label 'Profanity'`. The content alone passed, the charte alone
too, and each step 4, 5 or 6 added alone to steps 1 to 3 still passed. No word
was at fault: it is the image produced by the whole that triggers the filter, and the
refusal is stable for a given prompt. What unblocked it: rephrasing the two longest
notes ("Chaque mot au zoom, chaque case comptée" became "Chaque mot relu de
près", "Retoucher" and "Corriger" swapped between title and note). A refusal costs zero
tokens, so searching by cutting the content in two is free as long as it fails.

**During that search, never remove a block that carries a constraint.** The same
day, the block that set the direction of the arrows had been replaced by a short line for
a test, then forgotten: the next two draws rendered the bottom row from left to
right, so a wrong loop, for two paid images. Start again from the full prompt and only
change the suspect line.

On the OpenAI side, `gpt-image-2` requires a **verified** organisation; the script recognises this
refusal and says so, rather than letting you look on the key side.

### Take the word of the subject in the sense the user uses it

A generic word in the request ("agent", "skill", "hook") does not necessarily mean the
feature that bears that name in Claude Code. "skills vs agent" was treated as "skill vs
subagent", then renamed: two rounds lost. The request was about **an agent of any kind** (subagent, agent team, home-made agent built with an SDK). When the word has a broad sense
and a product sense, write the question in one line before drawing.

### Technical audience: do not frenchify any jargon

When the slides are in French, for a technical audience, the jargon stays in English in the slides as in speech: agent loop,
tools, tool call, container, health check, evaluators, ground truth, sampling, data processor,
inference profile, idle timeout, shadow mode, write gate, circuit breaker, synthetic traces, and the
agent names (Triage, Coder, Reviewer, Judge). "La boucle de l'agent", "outils", "la santé",
"évaluateurs" or "vérité de référence" sound wrong. The sentences stay in French. Reread
each slide with this list before showing it. A deck "pour travailler sur les specs" carries
on each slide a "Decided" box and an "Open" box, not a sales pitch.

Reusable sheet for subject diagrams (PR, review, versions), prompt
`exemples/planche-iso-sujets.txt`: twenty isometric objects. Cut out without `--agrandir`:
about 120 px, enough for a card diagram, too small for a full-screen slide. A "stop"
octagon is often seen in profile (very thin): for "raté", a red SVG cross reads better.
An Artifact asset upload refuses files outside the session paths: first copy the
PNGs into the scratchpad.

### Settle the charte BEFORE writing the prompt

**CRITICAL**: never start a generation on a guessed style. An image costs a
call; a question costs ten seconds. On 2026-09-08, a diagram was produced twice
in the dark charte of another deck before we learned it was going into a white
document: two images for a question never asked.

**1. Search, in this order.** Do not ask for what is already there:

- a charte or an image already approved earlier in the conversation;
- a document attached by the requester, PDF or screenshot;
- a deck or slides in the directory being discussed;
- the last image produced for this same subject.

**2. If nothing allows a choice, OPEN THE GALLERY, then ask ONE question with `AskUserQuestion`.**

**CRITICAL**: always launch the gallery **just before** the question, in the same turn:

```bash
$S/scripts/galerie.py
```

It opens in the browser a page with all the chartes, sorted by family, each
with its preview: **the same content rendered in each charte**, to compare by eye. A
click enlarges the image, a button copies the name. A charte is chosen by seeing it, not on
three words of description, and Claude Code shows no image in the terminal: hence the
browser. Say in one line that the gallery is open, then ask the question.

The question is asked with the tool, not as free text in the answer, because it is answered
with one click. `deck.sh --list` gives the raw list of names if needed.

The question is about **the destination, not about taste**. "Where is this image going?" gives the
style, the format and the tone at once; "which style do you want?" only gets a vague
answer. Wording that works, a short header and three named options:

> **Where is this visual going?**
> - *Plain slides*: strict grid, black and grey, one red block (charte `suisse`)
> - *Dark product deck*: midnight blue background, magenta accent (charte `deck-sombre`)
> - *Note or article*: hand-drawn cream paper (charte `main-levee`)

**There are more chartes than options.** `AskUserQuestion` takes four at most, and the
directory holds nearly forty. Offer the **three closest to the destination**: the
`chartes/README.md` sorts them into "plain", "illustrated", "expressive" and "cybersecurity", with the use of each.
"Other" covers the rest: the requester types there the name of a charte seen in the gallery.

**3. Ask as soon as there is a real choice, and ask at the same time.** `AskUserQuestion`
accepts several questions at once: if the layout is really open, ask
for it with the charte rather than in a second round. The options then carry an
ASCII mockup in `preview`, because a layout is compared by eye and not in prose:

```
  columns                         stacked
  ┌─────┐ ┌─────┐ ┌─────┐         ┌───────────────┐
  │  1  │ │  2  │ │  3  │         │       1       │
  │     │ │     │ │     │         ├───────────────┤
  └─────┘ └─────┘ └─────┘         │       2       │
```

**What you never ask**: the exact icons, the colour codes one by one, the number
of slides, the format when it follows from the destination. These are things that can be deduced
or that the model decides better. One question, two at most, never a questionnaire.

**4. After the answer, build on it.** If the requester provides a document rather than a
known charte, take down its charte (next section) and drop it into `chartes/` under a
short name. It will appear on its own in the options next time, and the question
will become easier to answer as the directory fills up.

### Generate

1. **Write the prompt in a file**, never on the command line. A good prompt is
   fifteen to forty lines, and a command line of that length becomes unreadable
   and gets truncated.
2. **Structure the prompt in two parts**: first the CONTENT (what each panel
   says, each label written word for word), then the CHARTE copied from
   `chartes/<nom>.txt`, without rephrasing it. **Reread the combination of the two looking
   for instructions that contradict each other**: it is the most expensive fault, and it does not
   look like an error.
3. Run:

```bash
$S/scripts/openai-image.py generate \
  --prompt-file /tmp/prompt.txt \
  --out ~/Desktop/mon-schema.png \
  --size 1536x1024
```

No `--quality`: MAI ignores it and it never changed anything measurable on gpt-image.
On MAI, `--size 1536x1024` comes out as 1248x832, announced on standard error. For a
16:9 slide, ask for `1376x768`, the widest format it accepts.

4. **Show the result to the user** with the file-sending tool, and ask them
   what they want to change. Never chain three generations without showing it:
   each image costs, and only they know if it is what they wanted.

`-n 3` produces three variants in one call, useful for a first draft when the layout
is not settled yet.

### A slide deck, not an isolated image

The most frequent case is not a single image: it is five slides that must look
alike. What makes them look alike is **a charte copied identically into
each prompt**. Keeping it in a single file prevents it from drifting from one slide to the next,
and above all prevents a fix from fixing only one slide out of five.

```
mon-deck/
  _charte.txt          background, title, cards, arrows, bans: copied as is
  01-contexte.txt      the content of slide 1, each label written word for word
  02-problematiques.txt
```

```bash
# with the directory's charte (mon-deck/_charte.txt)
$S/scripts/deck.sh mon-deck/ ~/Desktop/slides/

# or with a named charte, which lets you replay the same content in another style
$S/scripts/deck.sh mon-deck/ ~/Desktop/slides/ --charte suisse
```

The script assembles content + charte, runs the calls **in parallel**, and keeps the prompt
actually sent next to each PNG: without it, an image can be neither reproduced nor
fixed. `--dry-run` shows what would go out without spending anything. A slide that fails
does not take the others with it, and the exit code becomes 1.

**Split the content, do not copy it as is.** A plan dictated out loud rarely fits in
as many slides as it announces paragraphs. Three product families, four hundred
repos, four content types, then five needs: that makes twelve blocks, so two slides
and not one. Count the blocks before running, and tell the requester where you cut.

**What does not fit on the slide is told out loud.** A two-line clarification on
how work is split between two teams becomes an unreadable block. The card carries the
title, the voice carries the detail.

### Take down a charte from an existing document

"Fais-le avec cette charte" with a PDF or a screenshot attached has become the most
common entry. The charte of this skill (`style.md`) is then of no use: it is the one of the
document that must be followed.

1. **Read four to six pages**, not one. The title page and the dividers lie: they
   carry a solid background that the content pages do not have.
2. **Take down six things**, and nothing else: the background colour, the colour and position
   of the title, the typeface family (geometric, serif, rounded), the
   fill of the cards, the accent colour and where it is allowed to appear, and what
   lies around in the footer.
3. **Write it in a `_charte.txt`** in the format of the others, with the hexadecimal codes
   picked on screen rather than named.
4. **Do not have the logos drawn.** Leave the space and tell the requester, who
   will paste the real ones.

### Edit

**Always prefer editing to regenerating** to evolve an existing image.
There is no seed: a `generate` rerun with a slightly different prompt renders an
entirely different image, and the work already approved is lost.

```bash
$S/scripts/openai-image.py edit \
  --image ~/Desktop/mon-schema.png \
  --prompt-file /tmp/retouche.txt \
  --out ~/Desktop/mon-schema-v2.png
```

The edit prompt describes **the final image you want**, not the difference. "Un schéma
identique, mais dont le panneau de droite porte quatre cases au lieu de trois" works;
"ajoute une case" works much less well.

`--image` is repeatable: several sources let the model compose, for example
an existing charte plus a sketch.

`--mask` takes a PNG whose **transparent** areas will be redrawn and the rest
left intact. It is the only way to guarantee that an approved panel does not move.

**A MAI edit fixes a shape, not a word.** Measured on 2026-09-24 on the infographic
CLAUDE.md et settings: the same edit did shorten an arrow, but rendered
identically "féchier icri" and "~.claude" that it was supposed to fix. For a text
mistake, do not rerun `edit` hoping for better: switch to the hybrid path (text in SVG, see
below), or fix at the pixel level as a last resort.

**Replacing a whole note by an edit works, and `--size` is mandatory for it.** On
2026-09-25, on the stained-glass loop of `/infographie`: an `edit` that gave again two full
notes ("Claude Opus 5.5 écrit le contenu, puis la charte", "MAI-Image-2.6-Flash, un
appel par image") rendered them exact, the rest of the image intact. But without `--size`,
MAI rendered at 1248x832 instead of the original 1376x768, cropping the stained glass and cutting
the edges. Always pass to `edit` the size of the source image. A note rewritten in full
gets through where a wrong letter cannot be fixed.

**A wrong accent is fixed this way, by describing the accent.** The same day, "piége"
became "piège" in one edit. The prompt rewrote the whole note and described the accent:
"with a GRAVE accent on the e of "piège" (è, sloping down to the right), never é". The same
edit replaced the stray decor of the panel (a forest seen through the glass) with glass
from the charte. Reread all the text at zoom after an edit: it redraws the whole image.

**An edit that fixes a word can erase the neighbouring icon.** On 2026-09-26, on
the infographic "sans / avec plateforme agentique" (main-levee charte), an `edit` did
change "zèro" into "zéro" and unstick a badly placed icon, but silently removed
the notebook icon placed next to the corrected word. Free fix: take the icon from
the source image of the edit (same layout, offset of a few pixels at most) and
paste it back at the same coordinates (`-crop` then `-geometry +x+y -compose Over -composite`).
Cut the graft **under** the row's separator line, otherwise you take the old
line along, offset by a few pixels, which shows twice. Always compare the edited
image with its source, icon by icon, not only the targeted word.

**A process that starts over is drawn as a bounded loop, not as a ring.** The
first version chained six steps in a closed ring. Right version: the repetition lives
between Générer, Relire and Corriger, in a panel that carries its limit ("Trois tours au
plus"). The exit arrows carry their condition ("faute", "propre"). A ring says
that everything starts over, whereas only a part starts over, and never endlessly.

**A diagram that describes a tool names the models and tools of each step.** On the
same image, someone had to ask who writes the prompt and who generates the image: a path
"Prompt → Générer" without the model's name stays abstract. Write it from the first prompt.

**Fixing at the pixel level with ImageMagick shows.** Covering the wrong word with a rectangle of the
background colour, then rewriting with `-annotate`, gives a correct text but bolder and
sharper than the generated text around it, and the rectangle can be guessed. Four font and
colour settings changed nothing on 2026-09-24. Keep it for a draft.

**A charte must not let the text say what a mockup does not say.** Two blocks of
the same infographic were judged "incompréhensibles": a box "Ligne de commande : entre
managed et local" taken out of its context, and a scale "1 managed … 5 user" with no title.
Every list carries a title that says what it ranks and in which direction ("Priorité des settings
(1 gagne)"), and every isolated box is a complete sentence, never a label.

**An element that does not always exist must be stated as optional, everywhere it appears.** On the
same infographic, the "Managed" row suggested this level exists on every workstation,
whereas it only exists if IT deploys it. Mark it in three places: the label
("optionnel, si l'IT le déploie"), the cells of its row ("S'il existe : …") and every
list that repeats it. The dotted outline says the same thing at first glance, as
for what is only loaded on demand.

### Upscale an approved image without regenerating it

MAI caps at 1376x768 and a regeneration puts all the text back up to chance. When
the image is approved and needs to be sharper (zoom in PowerPoint, print), go through
Real-ESRGAN, installed with Upscayl (`brew install --cask upscayl`), on the command line:

```bash
B=/Applications/Upscayl.app/Contents/Resources/bin/upscayl-bin
M=/Applications/Upscayl.app/Contents/Resources/models
$B -i slide.png -o slide-2x.png -m $M -n ultrasharp-4x -s 2 -f png
```

Measured on 2026-09-22 on a photo slide: 1376x768 to 2752x1536 in a few seconds,
sharp letters, natural photos. `ultrasharp-4x` is a little sharper than `high-fidelity-4x`
on text and does not harden photos. Always upscale the approved version, never before
proofreading: the upscaler fixes no letter, it only cleans the edges.

### What to check on receipt, every time

- **The labels.** The model sometimes invents text. Reread every word of the image.
- **The accents.** When the text is in French: on `gpt-image-2`, write the labels in English by default: an
  accent rendered wrong ruins an otherwise successful image. **On MAI-Image-2.6,
  French gets through**: checked on 2026-09-08 on five slides, "levées", "problématiques",
  "échec", "incrémental" all correct. Reread anyway.
- **The count.** Three boxes requested, three boxes rendered. It is not guaranteed.
- **Reread the text by zooming, not by eye on the whole image.** A case mistake in the
  middle of a word goes unnoticed at real size. Crop the suspect area and enlarge it:

  ```bash
  magick image.png -crop 380x70+435+120 +repage -resize 300% /tmp/zoom.png
  ```

  That is how a "structuRAL" in a banner was caught, on 2026-09-08.

- **Extra accents, not only missing ones.** On 2026-09-24, on thirty-five MAI
  images of the same content (one per charte), **eighteen** carried a mistake: "étapé" or "étápe"
  for "étape" (fifteen times), "aprés" for "après" (eight times). No other spelling
  mistake on the thirty-five, and no charte escapes it by construction: plain, drawn or dark, all
  were hit. The model adds one more accent in a sentence that already has
  many. First search for these two words, and any word with a final "e" next to an "é".
  For an image to deliver, plan an edit (`edit`) rather than hoping for a clean draw.
- **A word that comes out wrong two draws in a row is replaced, it is not retried a third time.**
  On a timeline in the circuit-imprime charte, "composant avant fabrication" came out
  as "evat", "evir", "evant" over four draws, then "chez" as "ches",
  "chïz", "chis". The edit, for its part, added two mistakes elsewhere ("radio", "boîtiers").
  What worked: rewrite the note without the word ("Claude relit chaque composant", "5 exemplaires,
  générés par un script"), two draws in parallel, keep the clean one. On this charte, also add
  "no trace, pin, pad or arrow crosses or touches any text": without this sentence, a trace
  crossed a note.
- **Apostrophes and doubled letters.** On 2026-09-24, on six stained-glass draws of the same
  content: "limage" for "l'image" twice, "contennu" and "sinoin" once each.
  Look for the apostrophe in every elision, and the words where a letter may have doubled.
- **Hybrid path: a block whose height depends on the number of lines overflows its fixed frame.**
  On 2026-09-30, on "skill vs subagent", the 5-line YAML snippet went out of the 250 px panel
  planned for 4, and the first row of the table touched the bottom of the header cards.
  Compute the frame height from the longest content (`30 + 26 * lignes`), and leave
  at least 20 px between a frame and the text that follows it.
- **Hybrid path: adding a step to a flowchart means shrinking the box, not only the step.**
  On 2026-10-01, `1-permissions` went from 6 to 7 steps: with the step reduced from 108 to 92 px
  and boxes kept at 70 px, the "non" labels overlapped the next box. Keep
  at least 30 px between two boxes, and place the label in the middle of the gap
  (`y + FH + (PAS - FH) / 2`), never at a fixed offset.

### If ImageMagick no longer starts

On 2026-09-29, after a macOS update, `/usr/local/bin/magick` (x86_64 binary)
answered `Bad CPU type in executable`: Rosetta was no longer there. Crops, zooms and
contact sheets then go through Pillow, already installed with Python:

```bash
python3 -c "from PIL import Image; Image.open('a.png').crop((x1, y1, x2, y2)).save('zoom.png')"
```

Reinstall a native version: `brew install imagemagick` (ARM Homebrew, `/opt/homebrew`).
Done on 2026-09-29. The Homebrew version has no default font: `montage -label` fails
with `unable to read font`. Pass `-font /System/Library/Fonts/Helvetica.ttc`.

**Illustrate an article on a site that already has its charte: compose in the site's page, with no call.**
The site runs locally with the prod data. A module
served by the site (`out/_illus/composer.js`, loaded by `import()` in `browser_evaluate`) clones the
real rows of the chart into an absolute frame of the right size, with the site's classes. You
get the exact fonts, colours and flags, and figures that can be checked on the site.
Then, an element capture. Three traps. A 1280 px frame in a 1280 px window
captures the scroll bar: widen the window. Without `width: 100%`, the column of a flex frame
shrinks. On the MCP page, `scale: device` comes out at 1x: for 2x, go through
`browser_run_code_unsafe` and `deviceScaleFactor`. Finally, the site's orange and blue mean
"contre" and "pour": a neutral mention ("noté par le jury") stays grey.

**"An artistic image that symbolises the project": no charte, a scene.** Four chartes
offered can all miss the mark. What pleased at the first go: a single scene described as a poster (house in cross-section at blue hour,
rooms more or less warm, heat threads converging towards the screen), a style described in words
(gouache and ink, indigo, amber, gold palette), and a single imposed line of text, the title, with
"no other text anywhere". Two draws in parallel, exact title on both.

### The files of this skill

- `scripts/openai-image.py`: generate and edit, with no dependency outside the standard
  library. Routes to Azure MAI if `AZURE_API_KEY` exists, otherwise to OpenAI. Never
  displays a key.
- `scripts/galerie.py`: builds `chartes/galerie.html` from the chartes, the README and
  the previews, then opens it (`--no-open` to only build). Run it before each
  question about the charte.
- `chartes/apercus/`: one thumbnail per charte, all with the same content
  (`apercus/_source/01-cycle.txt`). A charte added without a preview shows as an empty box in the
  gallery: `chartes/README.md` gives the two commands to make one for it.
- `scripts/svg_hybride.py`: the hybrid path, a `Toile` that places components and vector
  text, then exports `.svg`, `.pdf` and `@2x.png` through `rsvg-convert`.
- `exemples/hybride-precedence-claude-md.py`: the full example of the hybrid path.
- `scripts/deck.sh`: a slide deck from a directory of prompts, shared charte
  (`--charte`, `--list`), calls in parallel, `--dry-run` to check before spending.
- `scripts/setup-key.sh`: stores the OpenAI key in the macOS Keychain with masked input, and
  wires `~/.zshrc` to read it back. To run once, by the user themselves.
- `scripts/detourer-planche.py`, `detourer-propre.py`, `detourer-bord.py`: cut out a sheet
  with a magenta background (see "Component sheets").
- `scripts/deck-artefact.py`, `deck-textes.py`, `deck-mesure.js`, `deck-captures.js`,
  `deck-planche.py`: assemble, proofread and check an HTML deck.
- `chartes/`: one charte per file, copied as is at the end of the prompt.
  `deck.sh --list` lists them, and they serve as options for the question asked to the
  requester. `chartes/README.md` says what each one looks like.
- `style.md`: the three layouts that work and the known traps, measured one by one.
  **Read it before writing a prompt**, that is where the value is.
- `engine/render.py`: the engine, YAML plus theme to PNG. With no model call.
- `engine/themes/`: one CSS per theme (`affiche`, `blueprint`, `notebook`), plus an optional
  script with the same name.
- `engine/assets/`: `rough.js` (MIT) and the language logos (simple-icons); the sheets,
  components, textures and vendor icons are added there locally.
- `engine/slice-sheet.py`: cuts a sheet into components, cropped on their alpha.
- `exemples/`: two YAML templates for the engine, full hybrid scripts, and
  prompts for sheets and textures.
- `requirements.txt`: the Python dependencies and the tools to install.

### Never ask for the key in the conversation

The session transcript is written **in clear text** on disk. A key pasted in the thread
stays there, in a file that no `.gitignore` protects. If it was pasted there anyway,
say so and offer to revoke it: it takes two minutes, and the doubt costs more.

### Cost

The script shows the consumption on standard error, after each call. Measured on
MAI on 2026-09-08, on nine images:

- **The output is constant, about 1030 tokens per image**, whatever the size. A
  1024x1024 costs 1024, a 1376x768 costs 1032. Making a smaller image saves
  nothing.
- **The input follows the length of the prompt**: 16 tokens for one line, 936 for a
  diagram prompt, 1244 for a full copied charte. It stays the minority, a little more than a
  third of the consumption.
- **An edit costs 64 tokens per source image**, on top of the output.

So: the price of a slide deck is counted in number of images, not in size nor in
prompt length. Copying a fifty-line charte costs almost nothing, rerunning
an image costs full price. Tell the user before chaining a series of
variants.

## Improvement

This skill improves with use: any correction from the user, failing command or trap you hit is fixed here, at the step concerned, with the date and the reason.
