---
name: visuel
description: "Eight shortcuts that make an idea visible (flowchart, blueprint, timeline, beforeafter, annotated, storyboard, comicstrip, promptupgrade), drawn by an images API (OpenAI or Azure MAI, through the script of the infographie skill) with a style guide that stays stable from one time to the next. Use when \"/visuel\", \"/visuel help\", « fais-moi un schéma », « rends ça visible », \"make me a diagram\", \"make it visible\"."
---

# Skill: visuel

**Triggers**: `/visuel`, `/visuel help`, `fais-moi un schéma`, `rends ça visible`, `make me a diagram`, `make it visible`

The eight shortcuts are called as the first argument: `/visuel flowchart …`,
`/visuel timeline …`. A skill only gives one command, hence this form rather than eight
skills that would share the same style guide and the same script.

**Description**: Eight shortcuts that make an idea visible, drawn by an images API
(OpenAI or Azure MAI), with a style guide that stays stable from one time to the next.

---

## Instructions

**Language**: write everything this skill produces for the user (help, messages, questions, and the
text in the image) in the user's language. The help below, the panel titles and the blanks of
`gabarits/*.md` are in English: translate them when the user speaks another language.

### How the skill is called

```
/visuel <command> <topic>
/visuel help
/visuel                      (nothing else: show the help)
```

The **first word** is the command, **everything else** is the topic. `/visuel annotated` also takes
a file path, since it edits an existing image.

**An unknown first word is not a topic.** `/visuel mon processus de recette` looks like
a valid request and is not one: « mon » is not a command. In this case, show
the help and say which word was not recognized, rather than guessing the closest command.
Guessing would draw a flowchart for someone who wanted a time axis, and a generation costs
money.

**Without a command, or with `help`, show exactly this, in the user's language, and stop** (generate nothing,
ask no question):

> **`/visuel <command> <topic>`**: make an idea visible, drawn by OpenAI.
>
> | Command | When | Example |
> |---|---|---|
> | `flowchart` | decisions and exceptions | `/visuel flowchart welcoming a group without a booking` |
> | `blueprint` | a system and its links | `/visuel blueprint the sound chain in the hall` |
> | `timeline` | an order and dependencies | `/visuel timeline setting up the station, August to December` |
> | `beforeafter` | a transformation | `/visuel beforeafter the visit before and after the station` |
> | `annotated` | where to look in an image | `/visuel annotated screenshot.png the three risks` |
> | `storyboard` | a series of shots | `/visuel storyboard the demo in six beats` |
> | `comicstrip` | a concept as a story | `/visuel comicstrip why measure latency` |
> | `promptupgrade` | improve an instruction | `/visuel promptupgrade <your prompt>`, which draws nothing |
>
> **About twenty short labels.** Measured on 2026-08-29 on `gpt-image-2`, two images:
> 40 labels out of 40 exact and all paths right. Proofread anyway.
>
> **`annotated` keeps the words and damages the lines.** On `gpt-image-2`, the 21 labels of
> the source came out intact, but its frame was redrawn crooked. Proofread the
> geometry, not the spelling.
>
> **If a mistake in a label would be serious**, use `/infographie`: its engine renders
> the text exactly, and for free.
>
> An image costs about twenty cents.

### The shortcut is not « make an image »

It is **changing the shape of the problem**. A paragraph hides a missing step; a
drawn sequence cannot. A vague plan reads very well as prose; laid out on a time
axis, the forgotten dependency jumps out.

So, before choosing a command, decide **what you need to see**: a sequence,
a hierarchy, a trade-off, a causality, a decision.

| Command | Use when you need to see | The question it forces |
|---|---|---|
| `/flowchart` | decisions, paths, exceptions | what happens next, and what changes the path? |
| `/blueprint` | the parts of a system and their links | how does all this really fit together? |
| `/timeline` | an order, milestones, dependencies | what must happen before this? |
| `/beforeafter` | a transformation | what changed, exactly? |
| `/annotated` | where to look in an existing image | where should attention go, and why? |
| `/storyboard` | a series of shots or screens | what does the audience see and hear at each beat? |
| `/comicstrip` | a concept as a story | what happens at each step? |
| `/promptupgrade` | the gap between a vague instruction and a precise one | which missing constraints would change the output? |

**Make the visual early, while it can still contradict the plan.** Made at the end, it
only illustrates what is already set.

### The text holds, the arrows do not

**Two measurements, and the second corrects the first.**

On the morning of 2026-08-29, on a poster with eight labels, `gpt-image-1` rendered « calence
DMX » for « cadence DMX », « éclairemont » for « éclairement », **two labels duplicated
and two gone without a word**. That is half of the text wrong.

**The same day, on the six commands of this skill: 41 labels out of 41 exact.** Accents,
typographic apostrophes and cedillas included, even where the prompt had written them
without accents (« Apres » came out as « Après », « ecrire » came out as « écrire »).

What separates the two cases is not established, so do not conclude that the text is
now safe. What is established: **a prompt that opens on the list of labels and an
instruction to reproduce them letter for letter, with a dozen short strings at most,
renders the text right six times out of six.** A poster that stacks a title, a banner, eight labels
and two annotations does not.

**On `gpt-image-1`, what failed every time was the links.** On `flowchart`, the
« non » branch joined the wrong box; on `blueprint`, the input box was connected
to nothing and two arrows started from the wrong block. Both images read well and **said
something other than what was asked**: more dangerous than a spelling mistake, which shows.

**`gpt-image-2` no longer makes this mistake**, on the two comparable tests: chain in the
right direction and feedback loop starting from the right block for one; for the other, a flowchart with
two diamonds whose eight paths all arrive where they should, « oui » and « non » branches
included. Two tests do not prove anything, so the pass on the arrows stays mandatory. It has simply become the one
that finds nothing, instead of the one that finds something every time.

So, when proofreading, two passes and not one:

- **the words**, against the list of labels, mechanically;
- **the arrows**, following each path with a finger.

**`annotated` is the special case, and what it damages changed with the model.** The edit
regenerates the whole image, it never draws on top: this is true of both models, and
it is what explains the two results.

On `gpt-image-1`, it damaged **the words**: the « non » of the flowchart came out as « ii nor »,
and the image got four annotations for three requested.

On `gpt-image-2`, the words hold. Checked on a flowchart with 21 labels: all intact,
accents included, and exactly three annotations for three requested, each placed at the right
spot. **The lines are what suffer**: the frame of the main area came out
broken at the top left and overflowing on the right.

So the proofreading of an annotated image is reversed: do not proofread the spelling, which holds, but
**look at the geometry**. And never annotate an image whose drawing matters more than its
message, a dimensioned plan or a layout diagram.

Three rules follow, and none is optional:

- **Few labels, and short ones.** A dozen per image, two to four words each.
- **Always show the list of requested labels beside the image**, so that
  proofreading is mechanical rather than done in good faith.
- **Never publish without having proofread the words AND the arrows.**

**When the text must be exact, this skill is not the right one.** An architecture diagram, a
mapping table, a versioned diagram: that is the `infographie` skill, whose engine
renders the text in HTML, so exact, and free. The test that separates the two: **would
a mistake in a label be serious?** If yes, `infographie`.

### Produce

1. **Choose the template** in `gabarits/<command>.md`. Each one holds what the command
   forces you to ask yourself, and its prompt with blanks.
2. **Fill in the blanks with the exact labels**, written by the requester or taken from their
   notes. Never paraphrase them: what is written in the prompt is what will be read on
   the image.
3. **Copy the style guide** from `charte.md` in place of `<CHARTE>`, as is, without
   rewording it. It was tuned so that two images made a month apart look alike.
4. **Write the full prompt in a file**, never on the command line: a good prompt
   is thirty to fifty lines long.
5. Generate:

```bash
$INFOGRAPHIE/scripts/openai-image.py generate \
  --prompt-file /tmp/<command>.txt \
  --out <output>.png \
  --size 1536x1024 --quality high
```

For `/annotated`, which edits an existing image:

```bash
$INFOGRAPHIE/scripts/openai-image.py edit \
  --image <source>.png --prompt-file /tmp/annotated.txt --out <output>.png
```

**The script comes from the `infographie` skill, it is not duplicated here.** It never shows
a key. `$INFOGRAPHIE` means the folder of the infographie skill (see « What you need before you
start »).

**Which engine really runs.** If `AZURE_API_KEY` is set, the
script uses Azure MAI (`MAI-Image-2.6-Flash` by default) and not `gpt-image-2`: the measurements written lower
on this page are about gpt-image, not about it. Two immediate consequences here:
`--quality high` of the command above is **silently ignored by MAI** (the script
reports it on stderr), and `--size 1536x1024` becomes 1248x832, as MAI caps at 1056768
pixels. To get gpt-image-2 back exactly, add `--backend openai`.

6. **Proofread the text of the image** against the list of labels, and tell the requester.

### What the style guide imposes, and why

Two opposing typefaces, a bold condensed one for the headline and a fine handwritten one
for the annotations: this opposition is what makes a poster readable from afar. Two
colors and not one more. Line-art pictograms, never solid fills.

**Do not let the model choose.** Without a copied style guide, two images of the same topic made
two days apart no longer have anything in common, and a series of images that do not look alike
reads like a patchwork, not like a file.

### Chain the commands

The gain is not in an isolated shortcut but in the sequence:

`/blueprint` to map → `/flowchart` on the uncertain handoff →
`/timeline` for its plan → `/annotated` to show the risk to someone →
`/comicstrip` when everyone needs to understand quickly.

From structure to decision, then execution, then communication.

### The test before keeping an image

Three questions, and at least one must find an answer:

1. what do I see now that was hard to notice in the paragraph?
2. which decision, sequence, relation or trade-off becomes explicit?
3. what remains assumed, missing or uncertain?

If none answers, it is decoration. A decorative image costs attention without
giving anything back, and a generation costs money.

### The most frequent mistakes

| Mistake | Why it fails | What to do |
|---|---|---|
| asking for an image without naming the thinking work | the model optimizes looks, not understanding | say whether you want a sequence, a hierarchy, a trade-off or a decision |
| letting the model fill in the blanks | you get a fiction that looks sure | have it **mark** what is missing, in a separate box |
| putting everything on a single image | overload replaces clarity | one image per question, then chain them |
| mixing altitudes | a strategy map next to execution steps becomes unreadable | a single altitude per image |
| too many annotations | each marker steals attention from the others | five at most |
| taking a nice drawing for proof | a clean diagram can encode a false assumption | ask what would make it false |

### Check the model before concluding anything

On 2026-08-29, everything above had been measured on `gpt-image-1` **while the account
had been serving `gpt-image-2` since April**. An outdated model does not return an error: it returns a
worse image, and you blame the prompt.

```bash
curl -s https://api.openai.com/v1/models -H "Authorization: Bearer $OPENAI_API_KEY" \
  | python3 -c "import json,sys;print([m['id'] for m in json.load(sys.stdin)['data'] if 'image' in m['id']])"
```

**To do again before any quality measurement**, and to compare with the `DEFAULT_MODEL` of the script.

### What you need before you start

- The `infographie` skill installed (plugin `infographie`): it holds the script
  `openai-image.py`. `$INFOGRAPHIE` means its folder. To find it:
  `find ~/.claude -path '*skills/infographie/scripts/openai-image.py' 2>/dev/null | head -1`,
  then go up two levels.
- Python 3 (standard library only for the script).
- An API key in the environment, never in a file or as an argument:
  - `OPENAI_API_KEY`, with a verified organization at OpenAI for the
    `gpt-image-*` models;
  - or `AZURE_API_KEY` and `AZURE_IMAGE_ENDPOINT` (the `.../mai/v1` URL of your
    Azure AI Foundry resource) for Azure MAI. `AZURE_IMAGE_MODEL` changes the deployment name if
    needed.

The script stops and says so if either is missing.

A generation in `high` costs around twenty cents: little per image, and a lot
per series of twenty tries. **Thinking about the content before launching** costs less than
launching again.

## Improvement

This skill improves with use: any correction from the user, failing command or trap you hit is fixed here, at the step it concerns, with the date and the reason.
