# tableau-de-bord

The `/tableau-de-bord` skill publishes the dashboard of a repo as a private claude.ai Artifact. It shows the progress of the specs (superpowers, OpenSpec, declared plans), the documents, and the feed of commits, PRs and the journal. You update it on demand with `/tdb`, without a hook.

## When to use it

- To follow the progress of a repo on a single page.
- To share a filtered view with a client.
- To show figures read live.

## What it produces

- An internal view, as a private Artifact.
- Optionally, a client view, filtered by a whitelist and by a leak check (paths, emails, hashes, repo URL, forbidden words).
- Optionally, a live view: figures read live from a claude.ai connector, read-only.

## Install

In one step (Claude Code 2.1.275 or newer):

```text
/plugin install tableau-de-bord --marketplace feraudet/skills
```

In two steps:

```text
/plugin marketplace add feraudet/skills
/plugin install tableau-de-bord@feraudet
```

## Requirements

- Claude Code connected to claude.ai with Artifacts, and `ArtifactData` for the live view.
- `git`.
- `python3` with PyYAML.
- `gh`, optional.

## Limits

- Outside claude.ai, it does nothing.
- The live view depends on the Dashboard Artifact type, in beta.
- The dashboard pages are in French: the page templates and the Python scripts set the section names, the default domains and the page title in French. The messages and questions of the skill follow the user's language.
