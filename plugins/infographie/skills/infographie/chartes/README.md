# The available chartes

A charte is copied **as is** at the end of a prompt, under the CONTENT. That is what
makes two images made a month apart recognisable as coming from the same hand.

**This file feeds the gallery** (`scripts/galerie.py`): each `##` section that contains
a table becomes a family, each row a thumbnail. A charte missing from these
tables still appears, in a "Non classées" family. The preview of each charte
is `apercus/<nom>.jpg`.

## Recorded from real documents

| file | what it looks like | what for |
|---|---|---|
| `deck-sombre.txt` | midnight blue background, lighter panel, magenta accent, light grey text | dark product deck |
| `main-levee.txt` | cream paper, hand-drawn panels, pastels, marker lettering | article, teaching note, sketchnote |

## Plain, for a document or a professional slide

| file | what it looks like | what for |
|---|---|---|
| `suisse.txt` | strict grid, grotesque, black and grey, a single signal red block | plain slide with strong impact |
| `editorial.txt` | ivory paper, newspaper serif, black rules, brick red figures, no frames | article, summary note, newsletter |
| `material.txt` | white background, rounded cards with soft shadow, primary blue, filled icons | product doc, user guide |
| `monochrome-bleu.txt` | five shades of a single blue, from light to dark along the sequence | report, committee |
| `ligne-fine.txt` | thin black lines on white, no fill and no frame | elegant one-pager |
| `sombre-neutre.txt` | charcoal, off-white text, muted green numbers | dark technical deck without magenta |
| `tableau-de-bord.txt` | dark observability-style tiles, green status chips | state of a system |
| `terminal.txt` | near-black background, box-drawing frames, phosphor green, amber numbers | CLI tooling, DevOps, agent |
| `blueprint.txt` | blueprint blue grid background, thin white line, monospace, cyan dimensions | architecture diagram as a technical drawing |
| `isometrique.txt` | small isometric scenes on slabs, light blue-grey background | infra, cloud, data flows |
| `metro.txt` | steps as stations on a green metro line | journey, roadmap, dependencies |
| `carte-heuristique.txt` | bubbles linked by coloured curved branches | scope of a subject, brainstorming |

## Illustrated, for a note or a presentation

| file | what it looks like | what for |
|---|---|---|
| `aquarelle.txt` | pale washes on grained paper, thin ink line, clean handwritten lettering | gentle note, vision, onboarding |
| `papier-decoupe.txt` | layered cut paper, turquoise, cream and coral | cover, vision |
| `argile.txt` | small plasticine objects on pastel slabs | onboarding |
| `origami.txt` | cards and objects in faceted folded paper | concept, transformation |
| `linogravure.txt` | black and red print, ink texture | poster |
| `manuel-vintage.txt` | 1950s technical manual, navy and halftone orange | procedure, user manual |
| `croquis-ingenieur.txt` | grid paper, graphite pencil, one word circled in red pencil | architecture idea, deliberate draft |
| `post-it.txt` | sticky notes on a whiteboard, written in felt pen | retro, workshop |
| `tableau-craie.txt` | slate green board, white chalk, yellow arrows, one word circled in pink | workshop, training |

## Expressive, for a workshop, a share or a demo

| file | what it looks like | what for |
|---|---|---|
| `neo-brutaliste.txt` | yellow, lilac and mint flat fills, thick black outlines, hard offset shadows | quirky internal presentation, demo |
| `risographie.txt` | two inks (fluorescent pink and blue), grain, slight print misregistration | poster, share visual |
| `bande-dessinee.txt` | one panel per step, speech bubbles, halftone dots, primary colours, no character | tell a scenario, before/after |
| `memphis.txt` | 1980s geometric shapes in the margin, bright flat fills | festive internal comms |
| `bauhaus.txt` | one red, yellow or blue primary shape per step | hook slide |
| `pixel-art.txt` | 16-bit game dialogue windows, pixel font | fun demo |
| `synthwave.txt` | purple night, pink and cyan neons, perspective grid | hackathon, event |
| `jeu-de-plateau.txt` | coloured squares, pawn and die | playful journey, training |
| `vitrail.txt` | coloured glass outlined with black lead | exceptional visual |

## Cybersecurity, for a security subject or a CISO audience

| file | what it looks like | what for |
|---|---|---|
| `soc-console.txt` | bluish black monitoring screens, cyan frames, green, amber and red lights | detection chain, alerts, monitoring |
| `dossier-classifie.txt` | typewritten sheets, kraft folders, black redaction, red stamp | sensitive data, confidentiality |
| `circuit-imprime.txt` | green circuit board, copper traces, one chip per step | technical chain, hardware, supply chain |
| `defense-en-profondeur.txt` | concentric ramparts, navy and gold shields | protection layers, successive controls |
| `radar.txt` | phosphor green radar screen, sweep, echoes | detection, surveillance, threats |

## The previews

Each preview renders **the same content** (a chain of four steps in French, in
`apercus/_source/01-cycle.txt`), so that the thumbnails can be compared with each other. The thirty-five were
generated on 2026-09-24. Eighteen carry an accent mistake ("étapé", "aprés"): it is
a MAI fault, not the charte's, see `SKILL.md`.

Adding a charte therefore also means making its preview, so that it does not show as an empty
box in the gallery:

```bash
cd <dossier du skill infographie>
scripts/deck.sh chartes/apercus/_source/ /tmp/apercu-<nom>/ --charte <nom>
magick /tmp/apercu-<nom>/01-cycle.png -resize 720x -quality 82 chartes/apercus/<nom>.jpg
```

`metro` and `jeu-de-plateau` follow their concept poorly on this preview (pipe-like line, squares
aligned instead of a journey), and `carte-heuristique` does not take its star shape there
because the content is a chain.

## Recording notes

A charte recorded from a document keeps its hexadecimal codes picked on screen, and nothing
of its brand. **No logo is in a charte, and that is on purpose**: a generated logo always comes out
approximate. Leave the space and paste the real one there.

`deck-sombre.txt` is the version without a character. A series can add a recurring
character to it, described in the `_charte.txt` of the series folder.

## Adding one

Recording the charte of an existing document is described in `SKILL.md`, section "Take down a
charte from an existing document". Drop the result here under a short name, add it to
a family above and make its preview: it will appear on its own in the gallery.
