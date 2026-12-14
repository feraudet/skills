# ux-humain

The `/ux-humain` skill walks through a mobile app (iOS, Android, Flutter, React Native) screen by screen, in the place of three personas: first use, rushed daily use, impaired use. It records the proven friction points, applies the fixes you choose, then walks the flow again to check.

## When to use it

- For a UX review of a screen, a flow or the whole app.

## What it produces

- A table of the proven friction points, ranked by severity, frequency and cost.
- The five fixes to do first.
- The underlying questions.

## Install

In one step (Claude Code 2.1.275 or later):

```text
/plugin install ux-humain --marketplace feraudet/skills
```

In two steps:

```text
/plugin marketplace add feraudet/skills
/plugin install ux-humain@feraudet
```

## Requirements

- None.
- Simulator or emulator screenshots are recommended. Without them, the skill works from test images or from the code.
