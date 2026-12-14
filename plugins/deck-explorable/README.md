# deck-explorable

The `/deck-explorable` skill builds an HTML deck. You present it with the arrow keys and explore it by clicking into detail pages, with a breadcrumb and a plan.

## When to use it

- For a presentation that must serve as a reference after the meeting.

## What it produces

A single standalone `dist/deck.html` file, images included. A check rejects scripts, iframes, external links that are not https, and images outside the deck.

## Install

In one step (Claude Code 2.1.275 or later):

```text
/plugin install deck-explorable --marketplace feraudet/skills
```

In two steps:

```text
/plugin marketplace add feraudet/skills
/plugin install deck-explorable@feraudet
```

## Requirements

- Python 3.10 or later, with no dependency.
- A driven browser, optional.

## Limits

- The navigation labels of the deck engine (Retour, Plan, Précédent, Suivant, « Détail → ») and the messages of the helper scripts are in French. The page text follows the user's language.
