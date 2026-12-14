# wrong-window

The `/wrong-window` skill forwards a message typed in the wrong window to the right Claude Code session. The session that received it by mistake then forgets the message and resumes its current task.

## When to use it

- A message went to the wrong session: `/wrong-window`, « mauvaise session » ("wrong session"), « pas pour toi » ("not for you").

## What it produces

- A proposal of the 3 most likely sessions, found with `ListAgents`.
- The exact text sent to the chosen session, with `SendMessage`.
- A copy of the text in the clipboard (macOS, Linux, Windows).

## Install

In one step (Claude Code 2.1.275 or later):

```text
/plugin install wrong-window --marketplace feraudet/skills
```

In two steps:

```text
/plugin marketplace add feraudet/skills
/plugin install wrong-window@feraudet
```

## Requirements

- The Claude Code tools `ListAgents`, `SendMessage` and `AskUserQuestion`.
- A clipboard tool.

## Limits

- An offline session receives nothing.
- The target session sees a message from another session, not from the user. It can ask for confirmation.
