---
name: back-to-home
description: Tells the Claude Code sessions paused by /go-to-home that the user is back, so they resume their task at their resume point after checking the real state. Use when "/back-to-home", « je suis de retour », « reprenez », « on reprend », "I'm back", "resume", "let's resume".
---

# Skill: back-to-home

**Triggers**: `/back-to-home`, « je suis de retour », « reprenez vos tâches », "I'm back", "resume your tasks"

**Description**: Restarts each session paused by `/go-to-home`, with its resume point.

**Prerequisites**: the Claude Code tools for coordination between sessions (`ListAgents`, `SendMessage`). The state file is `${CLAUDE_CONFIG_DIR:-~/.claude}/home-mode.json`, written by `/go-to-home` and called "state file" below.

**Language**: write everything this skill produces (resume message, summary) in the user's language. The templates below are in English: translate them when the user speaks another language. The keys and the state values of the state file (`READY`, `NOTHING RUNNING`, `NO ANSWER`, `TO VALIDATE`) stay in English, as `/go-to-home` writes them.

---

## Instructions

### 1. The paused sessions

1. Read the state file. File missing: take all the local non-`offline` sessions of `ListAgents`, without a resume point, and tell the user.
2. `ListAgents` (all pages) to know which sessions of the file still exist. A session that is gone: mark it « closed » for the summary.
3. Restart the `READY`, `TO VALIDATE` and `NO ANSWER` sessions. The `NOTHING RUNNING` sessions have nothing to resume. Reason for `NO ANSWER`: a session can read the pause message only after `/back-to-home`, and would stay paused without a resume message.

### 2. The resume message

Send to each session through `SendMessage` (exact name, ` [ref]` if two sessions have the same name):

```
The user is back: resume your task where you paused it.

Sent by /back-to-home from the session « <this session> », at the user's request.
Your resume point noted before the pause: <resume field of the file>.

1. Read the real state again before acting: ledger, tasks.md, git status and git log, subagents.
2. Check the connections that may have expired (cloud SSO, gh, MCP). If a connection needs the user, tell them instead of going on.
3. Restart your local servers if your task needs them, after checking that their ports are free.
4. Before an apply, a CI or a full test suite, synchronize with the other sessions of the same project, if there are any.
5. If your task was waiting for a validation from the user, do not restart it: tell them again in one sentence what you are waiting for.
6. If your machine has a session note or status, set it back to the current task.
```

### 3. This session too

Resume the task of this session at its resume point, with the same checks.

### 4. Summary

1. Rename the state file to `home-mode.last.json`, in the same folder (keeps the trace of the last pause).
2. Show a short table: session, resume point, message sent or not (session closed, `offline`, to validate in its window).

## Pitfalls

- The target session sees a message from another session, not from the user. It can wait for their validation before resuming: the user then validates in its window.
- A resume is not an approval for an action that needed the user before the pause (push, merge, apply, GitHub action): the session asks again.

## Improvement

This skill improves with use. After each use, fix this page as soon as something useful is learned: session that does not resume, expired connection forgotten, missing step. Write the rule at the step it concerns, short, with its reason. Say in one line: « Skill `/back-to-home` updated: ... ». Keep `/go-to-home` consistent with this skill.
