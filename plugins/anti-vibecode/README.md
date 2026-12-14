# anti-vibecode

The `/anti-vibecode` skill finds and fixes the 43 default settings that make a site look "AI-made": purple gradient, indigo buttons, bento grid, frosted glass, "AI" sparkles, inflated counters, no legal notice.

The list of signs is inspired by a public source, credited in the skill.

## When to use it

- Before you build a site: `regles` mode.
- For a report only on an existing site: `audit` mode.
- To fix: `corrige` mode, which handles what is missing first, with no invented content.

## What it produces

- A ✓/✗ list per sign, with file:line and the fix.
- A score out of 43.

A Python scanner finds 36 signs in the code on its own. The others are judged on the rendered page (320 px, 200% zoom, focus, contrast, reduced motion).

## Install

In one step (Claude Code 2.1.275 or later):

```text
/plugin install anti-vibecode --marketplace feraudet/skills
```

In two steps:

```text
/plugin marketplace add feraudet/skills
/plugin install anti-vibecode@feraudet
```

## Requirements

- Python 3, with no dependencies.
- Optional: a driven browser (Claude in Chrome, Playwright MCP).

## Limits

- The scanner `scripts/scan.py` prints its messages and the names of the signs in French. Claude translates them in its report when the user speaks another language.
