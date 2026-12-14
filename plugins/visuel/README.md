# visuel

The `/visuel` skill makes an idea visible through the image API. It offers eight shortcuts: flowchart, blueprint, timeline, beforeafter, annotated, storyboard, comicstrip, promptupgrade.

## When to use it

- To show a sequence, a system or a decision.
- When a wording mistake in the image is not a problem.

## What it produces

- A PNG image, with a fixed visual style.
- The list of labels to proofread.

Indicative cost: about €0.20 per image.

## Install

In one step (Claude Code 2.1.275 or later):

```text
/plugin install visuel --marketplace feraudet/skills
```

In two steps:

```text
/plugin marketplace add feraudet/skills
/plugin install visuel@feraudet
```

## Requirements

- The `infographie` plugin.
- `OPENAI_API_KEY`, or `AZURE_API_KEY` and `AZURE_IMAGE_ENDPOINT`.
