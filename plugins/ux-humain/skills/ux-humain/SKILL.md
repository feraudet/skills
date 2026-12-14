---
name: ux-humain
description: "Puts itself in the place of real people (personas with their constraints) to walk through a mobile app screen by screen, record each friction point and propose ranked fixes. Use when \"/ux-humain\", \"mets-toi à la place d'un utilisateur\", \"améliore l'UX de l'app\", \"review UX mobile\", \"parcours utilisateur\", \"est-ce que c'est simple à utiliser\", \"put yourself in a user's shoes\", \"improve the app UX\", \"mobile UX review\", \"user journey\", \"is it easy to use\"."
---

# Skill: ux-humain

**Triggers**: `/ux-humain`, « mets-toi à la place d'un utilisateur », « améliore l'UX de l'app », « review UX mobile », « parcours utilisateur », "put yourself in a user's shoes", "improve the app UX", "mobile UX review", "user journey"

**Description**: Walks through a mobile app (iOS, Android, Flutter, React Native) the way real people would, records the friction points with their evidence, ranks them, then fixes the ones the user chooses.

**Language**: write everything this skill produces for the user (personas, journeys in the first person, report, questions) in the user's language. The examples below are in English: translate them when the user speaks another language.

---

## Instructions

The goal is not a rules audit. The goal is to find where a real person hesitates, makes a mistake, gives up or gets tired. A friction point without a person and a precise step is not a friction point: it is an opinion.

### 1. Frame

- Read what the project already says: `CLAUDE.md`, specifications, mockups, existing personas. Do not ask again a question already decided.
- Skill argument: a screen, a journey or "the whole app". Without an argument: the main journeys.
- Note the project constraints that limit the fixes (style guide, accessibility, no network, texts in translation files).

### 2. Personas

Three personas, no more. Each one has a name, a goal, a usage context and **a strong constraint**. Take them from the project documents if they exist. Otherwise propose them and have them validated with `AskUserQuestion`.

Always cover these three profiles:

| Profile | Constraint that reveals the defects |
|---|---|
| First use | Knows neither the app nor its vocabulary. Reads little. Gives up in 30 seconds. |
| Hurried daily use | One hand, thumb only, 20 seconds, often interrupted. Knows the app by heart. |
| Impaired use | Depending on the app: pain or fatigue, low vision and large font, tremor, screen reader, full sunlight, stress. |

For a health app, the third profile is the most important: the person opens the app when they feel bad.

### 3. See the screens

In this order of preference:

1. Screenshots from a real device provided by the user.
2. Simulator or emulator launched for the occasion, with screenshots.
3. Images produced by the app's tests.
4. The code alone, as a last resort.

Flutter app: test images render text as rectangles as long as the fonts are not loaded. Load the app's font and `MaterialIcons-Regular.otf` (in `$FLUTTER_ROOT/bin/cache/artifacts/material_fonts/`) with `FontLoader` at the start of the test, set the screen to a phone size (390 x 844, density 2), then capture with `matchesGoldenFile` and `--update-goldens`. The images become readable and reveal the characters missing from the font (for example an arrow "→" rendered as a crossed-out square, invisible in the text tests). A thick black outline around a button is the test's keyboard focus, not a defect.

State in the report which source was used for each screen. A test image without readable text shows the structure, not the readability: say so.

Also read the code of the journey's screens: empty states, errors, loading, exact texts, target sizes.

### 4. Journeys

List 5 to 8 real tasks, worded the way the person would say them (« log my pain from this morning », not « create an entry »). Always include: the first launch, the most frequent task, correcting a mistake, a return after a week away.

For each task and each persona, go through step by step and note:

- what the person sees first, and what they are looking for;
- the number of taps and keyboard entries;
- every moment where they must read, remember, choose without knowing, or scroll;
- whether the target is reachable with the thumb (bottom of the screen) and large enough (44 pt iOS, 48 dp Android);
- what happens after the action: visible feedback, possibility to undo;
- what happens if they are interrupted and come back;
- the words they do not understand (jargon, abbreviation, internal term).

Write the journey in the first person, in one or two lines per step. Example: « I open the app. I see three cards. I do not know which one is for my pain from this morning: two of them talk about pain. »

### 5. Points not to forget

Check after the journeys, for what they did not reveal:

- empty states, first screen without data, screen with a lot of data;
- error messages: do they say what to do;
- large system font and text that overflows or gets cut;
- dark theme, contrast, meaning carried by color alone;
- screen reader: name of each button, reading order, described images;
- keyboard that hides the field or the submit button;
- destructive actions without confirmation or undo;
- consistency: same gesture, same word, same place from one screen to the next;
- daily load: what the app asks again although it already knows it.

### 6. Rank

One line per friction point, with its evidence:

| # | Friction | Persona | Screen and step | Severity | Frequency | Proposed fix | Cost |
|---|---|---|---|---|---|---|---|

- Severity: blocks (the task fails), slows down (it succeeds with effort), annoys.
- Frequency: every use, often, rare.
- Cost: small (text, size, order), medium (one screen), large (one journey).
- Sort by severity then frequency. Group the friction points that have the same cause.

Do not inflate the list. Ten proven friction points are worth more than forty remarks.

### 7. Output

1. Three sentences: what works well, the biggest problem, what could not be seen.
2. The table.
3. The five fixes to do first, with for each one what the person will see differently.
4. The fundamental questions that the review raises (a design choice to revisit), separate from the fixes.

### 8. Fix

- Ask with `AskUserQuestion` which fixes to apply (multiple choice, the recommended selection first).
- Apply them with the project's rules (tests first, texts in the translation files, theme colors).
- Then redo the journey concerned with the same persona, and say whether the friction point disappeared or moved.

### 9. Do not

- Do not judge a screen without saying who uses it and for what.
- Do not propose a redesign when a text or an order is enough.
- Do not announce "checked on device" without a screenshot from a device.
- Do not challenge a written decision of the project without saying so: report it as a fundamental question.

## Improvement

This skill improves with use, without the user asking: every correction from the user, missed friction point that a real test reveals later, or useless step is fixed here, at the step concerned, as a short rule with its reason, and is stated in one line: "Skill `/ux-humain` updated: ...". No one-off fact from the session and no secret.
