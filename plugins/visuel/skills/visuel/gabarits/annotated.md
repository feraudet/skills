# /annotated: when you look at the right thing without seeing the point

**The question it forces:** « where should attention go, and why? »

**Use for**: a screenshot, a dashboard, a plan, a chart.

**Five markers at most.** If everything is flagged, nothing is. What is cosmetic goes
in a separate note, not in a marker.

This command **edits an existing image**: it uses `edit` and not `generate`,
so the source file must be given.

## Prompt template

```
Annotate the attached image for <PUBLIC>.

CONTENT. Reproduce every callout text EXACTLY, letter for letter, accents included.

Add at most five numbered callouts. Each callout is a small navy circle with its number,
connected by a thin blue line to the place it points at, with a short handwritten label in
blue beside it. The callouts, in order:
  1. <WHAT TO NOTICE, AND WHY>
  2. <...>
  3. <...>

Do not redraw, recolour or reframe the original image. Only add the callouts on top of it.

A small boxed note, bottom, titled "No effect on the decision", listing:
  <WHAT IS COSMETIC>
```
