---
name: go-to-home
description: Tells all the Claude Code sessions of the laptop that the user is going home, now or at a given time, so they pause their task cleanly before that time. Collects their resume point, then says when the laptop can be closed. Use when "/go-to-home", "/go-to-home 18h30", « je rentre chez moi », « je ferme le laptop », « mettez-vous en pause », "I'm going home", "I'm closing the laptop", "pause yourselves".
---

# Skill: go-to-home

**Triggers**: `/go-to-home`, `/go-to-home <time>`, « je rentre chez moi », « je ferme le laptop à 18h30 », "I'm going home", "I'm closing the laptop at 18:30"

**Description**: Pauses all the local sessions before a given time (by default: right now), keeps their resume point for `/back-to-home`, then says when to close the laptop.

**Prerequisites**: the Claude Code tools for coordination between sessions (`ListAgents`, `SendMessage` with `notify_when_idle`). The state file is `${CLAUDE_CONFIG_DIR:-~/.claude}/home-mode.json`, called "state file" below.

**Language**: write everything this skill produces (pause message, table, final line) in the user's language. The templates below are in English: translate them when the user speaks another language. Keep in English the answer keywords, the keys and the values of the state file (`READY`, `NOTHING RUNNING`, `NO ANSWER`, `TO VALIDATE`): `/back-to-home` reads them.

---

## Instructions

### 1. The deadline

- Without an argument: immediate departure, deadline = now.
- With an argument (`18h30`, `18:30`, `18h`, `dans 20 min`, `in 20 min`): deadline at that time, today. A time already past counts as "now".
- Compute the time with `date` (never from memory) and write it `HH:MM`.

### 2. The sessions to warn

1. `ListAgents` (all pages, through `cursor`).
2. Keep the local `interactive` and `bg` sessions that are not `offline`.
3. Do not warn:
   - the `cloud` sessions: they run outside the laptop and go on;
   - the `offline` sessions;
   - the subagents of this session (this session stops them itself, step 5).

### 3. The pause message

Send to each session through `SendMessage` (exact name, ` [ref]` if two sessions have the same name), with `notify_when_idle: true`. The first text must stand on its own:

```
The user is going home and closes the laptop at <HH:MM | now>. Pause your task cleanly before that time.

Sent by /go-to-home from the session « <this session> », at the user's request.

Before <HH:MM>:
1. Start nothing that will not finish before that time: apply, CI, long build, test suite, new subagent.
2. Finish the current step if it ends before. Otherwise, stop it at a safe point.
3. Stop your subagents, your Monitors, your local servers and the automated browsers that you opened.
4. Write the real state where your task keeps it: ledger, tasks.md, project memory. Commit the local work if the project rules allow it. Push nothing new for the occasion.
5. If your machine has a session note or status, set it to « Paused: <resume point> ».
6. Answer through SendMessage to « <this session> » in one line: « READY | <task> | <resume point> », or « NOTHING RUNNING ».
```

If `<HH:MM>` is more than 30 min away, add: « Go on until then, without starting a step that goes past that time. »

### 4. Follow the answers

- The answers and the `[Cross-session idle notice]` arrive on their own. Do not run `ListAgents` again in a loop.
- A session that holds the message for the user's approval (`[Cross-session delivery notice]`): mark it « to validate in its window ».
- Write the state in the state file at each answer:

  ```json
  {"departure": "<ISO>", "deadline": "<HH:MM>", "sessions": [
    {"name": "<name [ref]>", "state": "READY|NOTHING RUNNING|NO ANSWER|TO VALIDATE", "resume": "<resume point>"}
  ]}
  ```

### 5. This session too

Apply to this session points 1 to 5 of the message, and add it to the state file with its own resume point.

### 6. The green light

When all the sessions have answered, or at the deadline, show a table: session, state, resume point. Then one line:

- « You can close the laptop » if everything is `READY` or `NOTHING RUNNING`;
- otherwise, the list of the sessions still active or to validate, with what to do in each window.

Cloud session still active: mention it in one line (« goes on without the laptop »).

Session in the `waiting` state in `ListAgents`: it waits for an answer from the user (question or permission) and does not read the message before that. As soon as the message is sent, report it to the user: « answer in its window or pause it yourself (Esc) ». Do not wait for it until the deadline, otherwise it stays silent to the end.

## Pitfalls

- The target session sees a message from another session, not from the user. Stopping its work carries no risk, so it usually obeys. If it refuses or waits for a validation, the user validates in its window.
- An apply or a migration in progress never stops in the middle: the session lets it finish and says so in its answer.

## Improvement

This skill improves with use. After each use, fix this page as soon as something useful is learned: session that refuses, answer format badly followed, time misunderstood. Write the rule at the step it concerns, short, with its reason. Say in one line: « Skill `/go-to-home` updated: ... ». Keep `/back-to-home` consistent with this skill.
