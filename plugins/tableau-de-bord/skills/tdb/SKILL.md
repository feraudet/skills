---
name: tdb
description: "Updates the dashboard of the current repo (generates the pages, sends the data, republishes what changed). Only way to update it, there is no hook. Use when \"/tdb\"."
---

# Skill: tdb

**Triggers**: `/tdb`

**Description**: updates the dashboard of the current repo, on demand.

---

## Instructions

**Language**: write everything this skill produces for the user (messages, the one-line summary) in the user's language.

`/tdb` only updates the dashboard. There is no git hook and no end-of-turn hook: nothing updates by itself. `/tdb` does not toggle the pause.

1. **Repo with its own procedure** (its `CLAUDE.md` or a project skill describes a dashboard tool): follow it. Usual shape of such a procedure:
   1. run the project script that generates the page and its data;
   2. if there is data to send, write it into the Artifact's store with `ArtifactData` `batch` (with the document versions), then mark the data as sent; if the page changed, republish it (`Artifact` tool, same URL, without `capabilities`), then mark it as published.

   A repo that removed its dashboard: answer that there is nothing to update.
2. **Other repo with `.claude/tableau-de-bord.yaml`**: run the section "Without argument: rebuild and republish" of the `tableau-de-bord` skill (`generer.py`, then `a-publier.sh <vue>` and republishing each view that changed).
3. **Neither one nor the other**: say that the repo has no dashboard and propose `/tableau-de-bord init`.
4. Tell the user in one line what was sent (data, page, nothing) with the dashboard URL.

The pause (`.claude/tableau-de-bord/.pause`) only concerns the URL line at the end of the answer; it does not prevent `/tdb` from updating.

## Improvement

This skill improves with use: every correction from the user, failing command or trap met is fixed here, at the step concerned, without one-off session facts or private data.
