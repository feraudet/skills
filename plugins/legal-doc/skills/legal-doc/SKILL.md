---
name: legal-doc
description: Convert markdown documents to professional legal-style HTML ready for PDF generation. Use when user requests "legal document", "formal document", "PDF from markdown", "professional document styling", or mentions legal/official document formatting.
allowed-tools: Read, Write, Bash, Edit, Glob
---

# Legal Document Generator

You are an expert at converting markdown documents into professional, legal-style HTML documents ready for PDF generation via browser print.

**Language**: write everything this skill produces for the user (messages, the `INSTRUCTIONS_PDF.md` file) in the user's language. The templates below are in English: translate them when the user speaks another language.

## Purpose

This skill teaches Claude how to transform any markdown document into a formal legal document with:
- Professional legal styling (Times New Roman, formal borders)
- Perfectly centered A4 layout
- Configurable table of contents
- Proper handling of diagrams and images
- Print-optimized CSS for browser-to-PDF conversion

## When to Use This Skill

Invoke this skill when the user requests:
- `/legal-doc [markdown-file]` - Convert to legal document with 2-level TOC (default)
- `/legal-doc [markdown-file] --toc-depth 3` - Convert with 3-level TOC
- `/legal-doc [markdown-file] --toc-depth 4` - Convert with 4-level TOC
- "Create a legal/formal/official document from markdown"
- "Convert to professional PDF document"
- "Generate investment memorandum / legal brief / formal report"

## Workflow

### Step 1: Validate Input

```bash
# Check if markdown file exists
test -f [markdown-file] && echo "File found" || echo "File not found"
```

### Step 2: Prepare CSS Template

Create the legal document CSS at `/tmp/legal-style-centered.css`:

**CRITICAL CSS RULES** (based on proven implementation):

```css
/* Legal Document Styling - A4 Centered and Properly Sized */

/* Box sizing for all elements - PREVENTS OVERFLOW */
*, *::before, *::after {
  box-sizing: border-box;
}

html {
  margin: 0;
  padding: 0;
}

body {
  font-family: 'Times New Roman', Times, Georgia, serif;
  font-size: 12pt;
  line-height: 1.8;
  color: #000000;
  background-color: #ffffff;
  max-width: 21cm;           /* A4 width */
  margin: 0 auto;             /* Centers content */
  padding: 1.5cm 2cm;
  text-align: justify;
  hyphens: auto;
}

/* Title Block */
#title-block-header {
  text-align: center;
  border-top: 2px solid #000000;
  border-bottom: 2px solid #000000;
  padding: 1.5cm 0;
  margin-bottom: 2cm;
  margin-left: -2cm;
  margin-right: -2cm;
  padding-left: 2cm;
  padding-right: 2cm;
}

.title {
  font-size: 18pt;
  font-weight: bold;
  letter-spacing: 2px;
  text-transform: uppercase;
  margin-bottom: 0.5cm;
}

.subtitle {
  font-size: 13pt;
  font-weight: normal;
  letter-spacing: 1px;
  margin-bottom: 0.3cm;
}

.date {
  font-size: 11pt;
  font-style: italic;
  margin-top: 0.5cm;
}

/* Table of Contents */
#TOC {
  border: 1px solid #000000;
  padding: 1.5cm;
  margin: 2cm 0;
  background-color: #fafafa;
}

#TOC::before {
  content: "TABLE OF CONTENTS";
  display: block;
  font-size: 14pt;
  font-weight: bold;
  letter-spacing: 1px;
  text-align: center;
  margin-bottom: 1cm;
  border-bottom: 1px solid #000000;
  padding-bottom: 0.5cm;
}

#TOC ul {
  list-style-type: none;
  padding-left: 0;
}

#TOC li {
  margin: 0.3cm 0;
}

#TOC a {
  text-decoration: none;
  color: #000000;
  border-bottom: 1px dotted #666666;
}

#TOC a:hover {
  border-bottom: 1px solid #000000;
}

/* Headings */
h1 {
  font-size: 16pt;
  font-weight: bold;
  text-transform: uppercase;
  letter-spacing: 1px;
  border-bottom: 2px solid #000000;
  padding-bottom: 0.3cm;
  margin-top: 1.5cm;
  margin-bottom: 0.8cm;
  page-break-after: avoid;
}

h2 {
  font-size: 14pt;
  font-weight: bold;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  margin-top: 1.2cm;
  margin-bottom: 0.6cm;
  page-break-after: avoid;
}

h3 {
  font-size: 12pt;
  font-weight: bold;
  margin-top: 1cm;
  margin-bottom: 0.5cm;
  page-break-after: avoid;
}

h4 {
  font-size: 12pt;
  font-weight: bold;
  font-style: italic;
  margin-top: 0.8cm;
  margin-bottom: 0.4cm;
  page-break-after: avoid;
}

/* Paragraphs */
p {
  margin: 0.5cm 0;
  text-indent: 0;
}

/* Lists */
ul, ol {
  margin: 0.5cm 0;
  padding-left: 1.5cm;
}

li {
  margin: 0.3cm 0;
}

/* Tables */
table {
  width: 100%;
  border-collapse: collapse;
  margin: 1cm 0;
  font-size: 11pt;
}

th {
  background-color: #000000;
  color: #ffffff;
  font-weight: bold;
  text-transform: uppercase;
  padding: 0.5cm;
  border: 1px solid #000000;
  text-align: left;
}

td {
  padding: 0.4cm 0.5cm;
  border: 1px solid #000000;
}

tr:nth-child(even) {
  background-color: #f5f5f5;
}

/* Strong/Bold */
strong {
  font-weight: bold;
}

/* Emphasis */
em {
  font-style: italic;
}

/* Horizontal Rules */
hr {
  border: none;
  border-top: 1px solid #000000;
  margin: 1.5cm 0;
}

/* Images and Figures - CRITICAL FOR DIAGRAM SIZING */
img {
  max-width: 100%;
  height: auto;
  display: block;
  margin: 1cm auto;
}

figure {
  margin: 1.5cm 0;
  text-align: center;
  page-break-inside: avoid;
}

figure img {
  max-width: 16cm;    /* Constrain diagrams to prevent overflow */
  max-height: 16cm;
  width: auto;
  height: auto;
  margin: 0 auto;
  display: block;
}

figcaption {
  font-size: 10pt;
  font-style: italic;
  margin-top: 0.5cm;
  text-align: center;
}

/* Print Styles - CRITICAL FOR PDF GENERATION */
@media print {
  html {
    margin: 0;
    padding: 0;
  }

  body {
    max-width: 100%;
    margin: 0;
    padding: 1.5cm 2cm;
  }

  @page {
    margin: 1.5cm 2cm;
    size: A4;
  }

  #title-block-header {
    margin-left: 0;
    margin-right: 0;
    padding-left: 0;
    padding-right: 0;
  }

  h1, h2, h3, h4 {
    page-break-after: avoid;
  }

  figure, table {
    page-break-inside: avoid;
  }

  a {
    color: #000000;
  }
}
```

### Step 3: Generate HTML with Pandoc

**Default TOC depth: 2 levels** (override with --toc-depth flag)

```bash
pandoc [markdown-file] \
  -o [output-name].html \
  --standalone \
  --toc \
  --toc-depth=2 \
  --number-sections \
  --css=/tmp/legal-style-centered.css \
  --embed-resources \
  --metadata title="[DOCUMENT TITLE]" \
  --metadata subtitle="[DOCUMENT SUBTITLE]" \
  --metadata date="$(date '+%B %d, %Y')"
```

**IMPORTANT FLAGS:**
- `--standalone`: Creates complete HTML document
- `--toc`: Generates table of contents
- `--toc-depth=2`: Limits TOC to 2 levels (configurable: 1-4)
- `--number-sections`: Adds section numbering
- `--embed-resources`: Embeds CSS and images (makes HTML portable)
- `--metadata`: Sets document title, subtitle, date

### Step 4: Start HTTP Server for Testing

```bash
# Kill any existing server on port 8765
lsof -ti:8765 | xargs kill -9 2>/dev/null || true

# Start new server in background
cd [directory-with-html] && python3 -m http.server 8765 &
sleep 2
```

### Step 5: Verify with Chrome

```bash
# Open the document in Chrome
open -a "Google Chrome" http://localhost:8765/[output-name].html

# Verify visually in Chrome:
# - Content is centered (not truncated on right)
# - Tables are aligned properly
# - Diagrams are sized correctly (not too large)
# - TOC has correct depth
# - No JavaScript console errors (Cmd+Option+J)
```

### Step 6: Generate User Instructions

Create an `INSTRUCTIONS_PDF.md` file with:

```markdown
# Instructions to Generate the PDF - Professional Legal Document

The file **[output-name].html** is now ready with the official legal document style.

**Fixes applied:**
- ✅ **Perfect centering**: Content centered with 2cm margins on each side
- ✅ **`box-sizing: border-box`**: The padding is included in the width to prevent any overflow
- ✅ **A4 maximum width**: 21cm max-width to match an A4 page exactly
- ✅ **No truncation**: All the content fits perfectly in the page
- ✅ **Centered tables and diagrams**: All the elements are correctly aligned
- ✅ **Table of contents**: [X] levels for clear navigation
- ✅ CSS optimized for printing with 1.5cm/2cm margins in @page
- ✅ Legal style kept (Times New Roman, formal borders, etc.)

## 📄 Generating the PDF with clickable links

### On macOS (Safari, Chrome, or Firefox)

1. **In the browser with [output-name].html open**, press:
   - **Cmd + P** (or File → Print)

2. **In the print window**:
   - **Destination**: Click "PDF" → "Save as PDF"
   - **Format**: A4
   - **Margins**: **Default** (the margins are already set in the CSS)
   - **Important options**:
     - ✅ **Enable background graphics** (to keep the colors and borders)
     - ✅ The table of contents links will be **automatically kept and clickable**

3. **Click "Save"** and name the file:
   ```
   [output-name]_FINAL.pdf
   ```

## ✨ Expected result

You will get a professional legal-style PDF with:
- ✅ **Content perfectly centered** on the A4 page
- ✅ **No truncation**: all the content visible
- ✅ **Well-aligned tables**: centered and not shifted
- ✅ **Times New Roman** font (legal standard)
- ✅ Formal layout with borders
- ✅ Table of contents **with clickable links** to each section
- ✅ Uppercase headings with formal borders
- ✅ Justified text with 1.8 line spacing
- ✅ Optimized diagrams (16cm max, all texts visible)
- ✅ Page numbers

## 🔍 Check before printing

Before creating the PDF, check in the browser that:
- [ ] The content is centered and does not overflow on the sides
- [ ] The tables are well aligned (no shift to the right)
- [ ] The diagrams display correctly with the text visible
- [ ] The table of contents is complete
- [ ] The formal legal style is applied (Times New Roman, borders)
- [ ] All the sections are present

---

**Printing from the browser is the recommended method because it keeps the hyperlinks and the legal style perfectly!** 📋⚖️
```

## Quality Standards

### CSS Must-Haves
- ✅ `box-sizing: border-box` on all elements (prevents overflow)
- ✅ `max-width: 21cm` with `margin: 0 auto` (centers on A4)
- ✅ `padding: 1.5cm 2cm` on body (consistent margins)
- ✅ `@media print` with `@page { margin: 1.5cm 2cm; size: A4; }`
- ✅ Figure images constrained to `max-width: 16cm; max-height: 16cm`
- ✅ Times New Roman font family
- ✅ Formal borders on title block and headings

### Common Pitfalls to Avoid

❌ **DON'T** use `width: 100%` on body (causes overflow with padding)
✅ **DO** use `max-width: 21cm` with `margin: 0 auto`

❌ **DON'T** forget `box-sizing: border-box` (causes content truncation)
✅ **DO** apply it globally with `*, *::before, *::after`

❌ **DON'T** let diagrams be unconstrained (they'll overflow A4)
✅ **DO** set `max-width: 16cm; max-height: 16cm` on `figure img`

❌ **DON'T** use process substitution for CSS (`--css <(cat ...)`)
✅ **DO** write CSS to temp file and reference with `--css=/tmp/...`

❌ **DON'T** forget `--embed-resources` (CSS won't be included)
✅ **DO** always use `--embed-resources` for portable HTML

### TOC Depth Guidelines

- **1 level**: Executive summaries, short briefs (only H1)
- **2 levels**: Standard legal documents, memorandums (H1, H2) - **DEFAULT**
- **3 levels**: Detailed reports with subsections (H1, H2, H3)
- **4 levels**: Complex technical documents (H1, H2, H3, H4)

## Checklist

Before delivering to user:
- [ ] HTML file generated successfully with Pandoc
- [ ] CSS embedded (file is portable)
- [ ] HTTP server started and document accessible
- [ ] Chrome verification shows:
  - [ ] Content centered (no right-side truncation)
  - [ ] Tables aligned properly
  - [ ] Diagrams sized correctly (not too large)
  - [ ] TOC has correct depth
  - [ ] No console errors
- [ ] `INSTRUCTIONS_PDF.md` created for user
- [ ] User informed of:
  - [ ] HTML file location
  - [ ] How to print to PDF (Cmd+P)
  - [ ] Quality checkpoints before printing

## Example Usage

```bash
# User invokes skill
/legal-doc Investment_Memorandum.md

# You execute:
# 1. Create CSS at /tmp/legal-style-centered.css
# 2. Run: pandoc Investment_Memorandum.md -o Investment_Memorandum_Legal.html --standalone --toc --toc-depth=2 --number-sections --css=/tmp/legal-style-centered.css --embed-resources --metadata title="..." --metadata subtitle="..." --metadata date="..."
# 3. Start HTTP server on port 8765
# 4. Open in Chrome to verify layout
# 5. Create INSTRUCTIONS_PDF.md
# 6. Inform user document is ready
```

```bash
# With custom TOC depth
/legal-doc Investment_Memorandum.md --toc-depth 3

# You execute same steps but with --toc-depth=3 in Pandoc command
```

## Output Format

Always inform the user:
1. **HTML file generated**: `[filename].html` ([size] KB)
2. **TOC depth**: [X] levels
3. **Document opened in browser** at: `http://localhost:8765/[filename].html`
4. **Instructions file**: `INSTRUCTIONS_PDF.md` created
5. **Next step**: "Open the HTML in your browser and print to PDF (Cmd+P)"

## Supporting Files

This skill includes (in the skill's own directory):
- `legal-style-centered.css` - The proven CSS template (copy it to `/tmp/legal-style-centered.css` instead of retyping it in Step 2)
- `INSTRUCTIONS_PDF_TEMPLATE.md` - Template for user instructions (`{{OUTPUT_FILE}}`, `{{OUTPUT_FILE_BASE}}`, `{{TOC_DEPTH}}`)

## Prerequisites

- `pandoc` 2.19 or later (for `--embed-resources`)
- `python3` (local HTTP server) and a browser to print to PDF (Chrome recommended)
- `open` is the macOS command; on Linux use `xdg-open`, and `Ctrl+P` instead of `Cmd+P`

## Improvement

This skill improves with use: any correction from the user, failing command or pitfall found is fixed here, at the relevant step, without one-off session facts or private data.
