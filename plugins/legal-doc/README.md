# legal-doc

The `/legal-doc` skill turns a Markdown file into legal-style HTML: Times New Roman, centered A4, numbered sections, ready to print as PDF. It keeps tables and diagrams from overflowing the A4 page.

## When to use it

- For a formal or legal document written in Markdown, to print as PDF.

## What it produces

- An HTML file with a table of contents on 1 to 4 levels (2 by default).
- An `INSTRUCTIONS_PDF.md` that explains how to print to PDF from the browser.

## Install

In one step (Claude Code 2.1.275 or later):

```text
/plugin install legal-doc --marketplace feraudet/skills
```

In two steps:

```text
/plugin marketplace add feraudet/skills
/plugin install legal-doc@feraudet
```

## Requirements

- `pandoc` 2.19 or later.
- `python3`.
- A browser.

## Limits

- The SKILL.md of this skill is in English.
