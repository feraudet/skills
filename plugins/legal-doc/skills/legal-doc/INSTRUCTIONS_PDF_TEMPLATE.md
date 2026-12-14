# Instructions to Generate the PDF - Professional Legal Document

The file **{{OUTPUT_FILE}}** is now ready with the official legal document style.

**Fixes applied:**
- ✅ **Perfect centering**: Content centered with 2cm margins on each side
- ✅ **`box-sizing: border-box`**: The padding is included in the width to prevent any overflow
- ✅ **A4 maximum width**: 21cm max-width to match an A4 page exactly
- ✅ **No truncation**: All the content fits perfectly in the page
- ✅ **Centered tables and diagrams**: All the elements are correctly aligned
- ✅ **Table of contents**: {{TOC_DEPTH}} levels for clear navigation
- ✅ CSS optimized for printing with 1.5cm/2cm margins in @page
- ✅ Legal style kept (Times New Roman, formal borders, etc.)

## 📄 Generating the PDF with clickable links

### On macOS (Safari, Chrome, or Firefox)

1. **In the browser with {{OUTPUT_FILE}} open**, press:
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
   {{OUTPUT_FILE_BASE}}_FINAL.pdf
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
