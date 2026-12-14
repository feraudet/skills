---
name: anti-vibecode
description: "Finds and fixes the 43 signs of an AI-made website (purple gradient, indigo buttons, bento grid, frosted glass, \"AI\" sparkles, inflated counters, no legal notice...) while building, redoing or reviewing a site. Use when \"/anti-vibecode\", \"ça fait IA\", \"vibecodé\", \"audit du site\", \"relis le design du site\", \"looks AI-made\", \"vibecoded\", \"site audit\", \"review the site design\", or before delivering a web page."
argument-hint: "[regles | audit | corrige] [path]"
---

# Skill: anti-vibecode

**Triggers**: `/anti-vibecode`, `ça fait IA`, `vibecodé`, `audit du site`, `looks AI-made`, `vibecoded`, `site audit`

**Description**: a site generated without direction picks up the same 43 default settings, and the visitor reads "made by an AI, nobody looked at it". This skill forbids them, finds them and replaces them with a real choice. Idea taken from the Codelynx sheet https://codelynx.dev/ressources/liste (skill by Melvynx, no license: list and scanner rewritten here).

**Language**: write everything this skill produces for the user (the stated choices, the audit list, messages, questions) in the user's language. The templates below are in English and the scanner prints French sign names: translate them when the user speaks another language.

**Prerequisites**: Python 3 (no external library) for the scanner. For the review by eye, a browser that Claude can drive (Claude in Chrome, Playwright MCP server or equivalent); otherwise the user does the review from the list provided.

---

## Instructions

Argument after `/anti-vibecode`: `regles` (default), `audit [path]` or `corrige [path]`.

### Mode `regles` (before building a page)

Read `references/signes.md` and apply it for the whole session. Before writing a page, set three choices and state them in one line:

- the brand color (not purple or indigo, unless it is the brand);
- the font (the one from the site's style guide; otherwise something other than Inter, Geist or Space Grotesk);
- the layout idea (something other than a centered title and three cards).

Then answer "43 rules active" and the three choices.

### Mode `audit` (report only, no change)

1. Scan the project. The script is in this skill's folder (path given when the skill loads):

   ```bash
   python3 ${CLAUDE_SKILL_DIR}/scripts/scan.py <project root>
   ```

2. Open the rendered site in the driven browser: dev server (on a free port) or live site. Check the "by eye" signs listed by the scanner, then:
   - one whole page, one user journey at a time;
   - the empty, loading and error states if they exist;
   - 320 px width and 200 % zoom: nothing cut off, nothing out of reach. Known trap: resizing the window can have no effect (`innerWidth` unchanged, for example on a high-density screen); then load the page in a 320 px wide, same-origin `iframe`, injected with JavaScript;
   - visible keyboard focus, text contrast, no information carried by color alone;
   - `prefers-reduced-motion` respected;
   - browser console errors: collect them and report them.
3. Review the home page texts for AI tics: "it's not X, it's Y", hollow words (boost, revolutionize, effortless), lists of three, em-dashes.
4. Return a list: `✓ NN sign` when it is clean, `✗ NN sign  file:line → fix` otherwise, then `NN/43 signs found`. A scanner false positive (pattern in code that is not displayed, content of a quoted article) is marked "false positive" with the reason.

### Mode `corrige`

- Audit first, then fix from the most visible to the least visible. The section "What is missing" always comes first: a site without a legal notice cannot be delivered.
- Follow the "Instead" column. Never replace one cliché with another (purple gradient → blue gradient is still the same sign).
- The site's style guide wins: `DESIGN.md`, tokens, existing CSS variables.
- Never invent content: no fake testimonial, figure or client logo. If it does not exist yet, remove the block and ask the user for the real one.
- Legal notice and privacy policy: the company's real information, looked up in the repo (`CLAUDE.md`, `README`, existing page) or asked from the user; `TODO` fields for what is missing. Public site with an audience measurement tool: consent banner.
- Run the scanner again at the end and show the count before and after.
- If another Claude Code session already works in the site's repo, hand it the fix instead of changing its files in parallel.

## Improvement

This skill improves with use: every correction from the user, scanner false positive, failing command or trap met is fixed here, in `references/signes.md` or in `scripts/scan.py`, where the rule applies, in one short line with its reason.
