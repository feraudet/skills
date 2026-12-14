# go-to-home

Two skills to close the laptop without losing work in progress. `/go-to-home [time]` asks all local Claude Code sessions to pause cleanly before the departure time. `/back-to-home` restarts each session at its resume point.

## When to use it

- Before you leave, now or at a given time: `/go-to-home` or `/go-to-home [time]`.
- When you are back, to resume all sessions: `/back-to-home`.

## What it produces

- The resume point of each session, collected in a JSON state file (`home-mode.json` in the Claude Code configuration directory).
- A table of the sessions, and the moment when the laptop can be closed.
- When you are back, the restart of each session, after a check of the real state and of expired connections (SSO, tokens).

## Install

In one step (Claude Code 2.1.275 or later):

```text
/plugin install go-to-home --marketplace feraudet/skills
```

In two steps:

```text
/plugin marketplace add feraudet/skills
/plugin install go-to-home@feraudet
```

## Requirements

- The `ListAgents` and `SendMessage` tools (with `notify_when_idle`) of Claude Code.
- `date`.
- Optional variable: `CLAUDE_CONFIG_DIR`.

## Limits

- The session states mentioned are those of the current version of Claude Code.
