# ip-risk-analysis

The `/ip-risk-analysis` skill assesses the risk of a trademark conflict for a project, product or brand name. It first asks questions (sector, territories, project type), then runs at least 5 web searches, including the EUIPO and USPTO databases.

## When to use it

- Before you settle on a project, product or brand name.

## What it produces

A `risques-ip.md` file with a risk level for each similar trademark, the sources and 3 or 4 options.

## Install

In one step (Claude Code 2.1.275 or later):

```text
/plugin install ip-risk-analysis --marketplace feraudet/skills
```

In two steps:

```text
/plugin marketplace add feraudet/skills
/plugin install ip-risk-analysis@feraudet
```

## Requirements

- The `WebSearch` and `AskUserQuestion` tools of Claude Code.

## Limits

- It is a preliminary analysis. It does not replace a lawyer.
