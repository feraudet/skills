# to-pdf

The `/to-pdf` skill converts a Markdown, HTML or text file to PDF. It fixes the Markdown before Pandoc (lists stuck to the paragraph above), without touching the source file.

## When to use it

- To get a clean PDF from a Markdown, HTML or text file.
- To keep the same style from one export to the next on the same file.

## What it produces

- A PDF in one of 4 styles: professional, technical, minimal, report.
- The chosen style, kept per file in `.pdf-config.json`.

Recommended engine: Chrome (headless printing). Pandoc with LaTeX is still possible.

## Install

In one step (Claude Code 2.1.275 or later):

```text
/plugin install to-pdf --marketplace feraudet/skills
```

In two steps:

```text
/plugin marketplace add feraudet/skills
/plugin install to-pdf@feraudet
```

## Requirements

- `pandoc`.
- Chrome or Chromium.
- `python3`.
- `xelatex` or `wkhtmltopdf` for the LaTeX path.
