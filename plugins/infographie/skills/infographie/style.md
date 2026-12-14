# The visual charte, to copy into the prompt

This block is what makes two infographics produced weeks apart recognisable
as coming from the same hand. Copy it **as is** at the end of the prompt, and describe
above it only the CONTENT.

**It is no longer the only charte, nor the source to copy.** It now lives in
`chartes/main-levee.txt`, next to `suisse.txt` and `deck-sombre.txt`; that is where
to read it from, and `deck.sh --list` lists them. The block below is a reading copy of it,
kept here because the rest of this file refers to it.

```
STYLE: hand-drawn notebook infographic, warm cream paper background (#FDF6E3), soft
rounded panels with thin dark outlines, friendly marker-pen lettering, gentle pastel
fills (sage green, dusty rose, soft amber, pale lavender), small hand-sketched icons,
subtle drop shadows, no photorealism, no 3D, no gradient meshes.
NO sparkles, NO stars, NO twinkles, NO decorative glints anywhere on the image.
LAYOUT: a bold hand-lettered title across the top with a hand-drawn underline; the body
organised in clearly separated panels; a highlighted summary banner across the bottom.
TEXT: Spell every label EXACTLY as written above, including the long explanatory notes.
Do not invent extra text, do not add lorem ipsum, do not add a watermark or a signature.
```

## The three layouts that work

**Two-panel comparison.** The left panel carries the state endured (pink header), the
right one the state wanted (green header), and a big arrow between the two carries the
transformation in three words. Under each panel, a row of captioned icons: the
costs on the left, the benefits on the right. It is the layout of the original example.

**Chain of steps.** Three to five numbered blocks linked by arrows, each with a
short title and two words of explanation. Beyond five, the model squeezes the text and
readability collapses.

**Stacked before / after.** Two horizontal bands, one above the other, useful
when the comparison is about a sequence rather than two worlds.

## What an infographic never contains

**No date.** It mechanically dates the image: in three months, a reader will read it
as an old state while the behaviour described is still true.

**No reference to a test, a measurement, a run or a case number.** It speaks to whoever
ran the campaign, not to the reader, who has no way to check it nor even to know what
it refers to.

Write the behaviour **in the present tense and without proof**. "Il ne répond pas à un commentaire
adressé à quelqu'un d'autre", not "mesuré tel jour : trois commentaires, trois silences".
The measurement keeps its full place in the e2e corpus, commit messages and code
comments, where it can be checked.

## What fails, and how to avoid it

**Long text is unreadable.** Text rendering remains the weak point of these models.
Any label of more than five words comes out distorted or invented. Write the complete
sentences in the prompt, but ask for them to be rendered **short** in the image.

**The number of labels is not the constraint: their LENGTH is.** Measured on
2026-09-01 on a diagram with twenty-five labels, a ring of five stations and eight
panels: all twenty-five came out exact, accents included, with no truncation and no
missing element. What made the previous attempts unreadable was not the quantity,
it was the sentences. As long as each line fits in three to five words, the model follows a
busy plan without weakening, and the render is more beautiful than the engine's.

**Explanatory notes get through too.** Measured on 2026-09-01 on the panel "Un motif,
jamais un accident" then on a whole sheet: notes of fifteen to
twenty-five words came out exact, accents included, including one of one hundred and thirty-seven
characters. The opposite claim, written here before, is wrong.

**A glued technical identifier is distorted, whatever its length.** Measured on
2026-09-09 on three generations of the same infographic: `mariadb` came out as `mariadab`,
then `mariardb`. Spelling it letter by letter in the prompt ("il n'y a AUCUNE lettre
entre le d et le b") changed nothing. It is not the length that is at fault, it is
the word the model does not read as a word: two stems glued with no separator. In
the same image, `db_instance_master_user_secret_arn`, much longer but split by
underscores, came out exact two times out of two.

Workaround: separate the stems when the context allows it, "Module RDS MariaDB"
rather than "tf-module-rds-mariadb". When the exact name is essential and it
is glued, it is a case for the engine, which renders the text as written.

**An edit does not fix a spelling mistake.** Measured the same day: an `edit`
describing the final image wanted and giving again the two correct words rendered an image
identical, mistakes included, for the price of a call. Editing moves, replaces and
recomposes; it does not rewrite a letter. A text mistake is dealt with at the next
generation, or not at all.

**What gets lost is not the text, it is fidelity to detail.** The model renders a beautiful
interpretation of what you describe to it: a grid requested without dimensions comes out as 5 by 3
instead of 6 by 6, the icons it chooses can introduce a misreading (sheds
drawn for "dépôts", which means a Git repo), and two generations never give the
same image. Write in the prompt everything that must be exact, including quantities.

**The model adds text that was not asked for.** Hence the line "do not invent extra text". Check
it on receipt: if a stray label appears, a targeted edit is more
effective than a regeneration.

**"Do not invent extra text" is not enough against handwritten annotations.** Measured
on 2026-09-01 on a sheet of eight posters: six came out exact, and two
added up to seven pencil annotations that nobody had asked for. Two of
them were staging notes addressed to the speaker, "Make the point stick."
and "Change the habit.", placed on a slide meant for a room. The charte's style
allows handwriting, so the model produces some to fill the margins.

What worked, added after the charte and regenerated:

```
CRITICAL TEXT RULE: the ONLY text anywhere on this image is the text listed above. Do NOT
add handwritten annotations, aside notes, arrows with commentary, taglines, presenter
notes, or any explanatory scribble in the margins. No handwriting of any kind.
```

Two regenerations, two clean images. Put it in as soon as an image must be projected
in front of an audience: an invented annotation is plausible and reads as intended.

It is the **title** it invents first, and two times out of two when the prompt does not
ask for one: "CYCLE DE RÉTROACTION" then "La boucle de la correction continue" on two
images that already carried their title in the centre. You may as well give it one explicitly rather
than ask it to put none.

**Vertical text is lost in advance.** Measured on 2026-08-19: a central band
requested with a title above five stacked chips rendered the word "Languages"
rotated by 90 degrees and misspelled, and the five labels disappeared in favour of
scribbles. Never ask for rotated text, nor a narrow column full of words:
put the list **in a row**, across the full width, under the panels.

**A row of captioned icons loses its captions if it is tight.** In the same image,
`No merge`, `No CI files` and `Human reviews` shrank to "No", and a fourth
icon with no caption appeared. Give these rows **the full width** of the image, and not
the foot of a panel.

**French accents depend on the backend.** When the labels are in French: on `gpt-image-2`, they come out badly: write
the labels in English, even when the conversation is in French. **On
`MAI-Image-2.6`, French gets through.** Measured on 2026-09-08 on five slides and about
sixty labels: "levées", "problématiques", "échec", "incrémental",
"Modèle de données", all correct. Write directly in French when this backend runs,
and reread anyway.

**`edit` WITHOUT a mask is not an edit, it is a guided regeneration.** Measured on
2026-08-19: an edit prompt explicitly listing everything that had to be KEPT
still lost the severity legend, one line of text, one language out of five and one
guarantee out of three, while correctly fixing the two targeted areas. The model redraws
the whole image from the source.

Practical consequence: **"KEEP UNCHANGED" is a wish, not a guarantee.** To protect
an approved area, you need `--mask`, a PNG whose transparent areas alone will be
redrawn. Without a mask, fixing the prompt and regenerating costs the same price and gives a
more predictable result than an edit.

**A component sheet is requested in the grid the model makes naturally.**
Measured on 2026-08-20: eight objects requested in 4×2 gave **six** objects in **3×2**, two
gone silently. The same six, requested again explicitly in 3×2 with "exactly six, none
omitted, none added", all came out. Asking for fewer and naming the grid costs less
than a second call.

**The transparent background only works on OpenAI.** MAI accepts `--background` then ignores it
silently; the script reports it on stderr. A component sheet therefore remains a
job for `--backend openai`. There: `--background transparent
--output-format png` renders a real alpha channel, measured at 27% opaque pixels on a
sheet. Without the format that carries it, transparency is silently ignored.

**Reusing the same character from one cell to the next works**, provided you write it:
"the SAME friendly little robot, seated at a workbench" did render the same
figure twice. That is what makes a sheet tell a story instead of lining up icons.

**Count the elements on receipt, one by one.** Five chips requested, four
rendered, and nothing reports it. The model never says it dropped something.

**What the model invented that was GOOD disappears at the next regeneration.** Measured on
2026-09-01: a prompt asked for "deux lignes de code monospace, une barrée en rouge et
une en vert", and the model rendered on its own a real security fix,
`acl = "public-read"` becoming `acl = "private"`. The slide gained a lot from it, and none of
that was in the prompt. Rerunning the image to fix a badly placed button
would have lost it without anything reporting it.

**Before any regeneration, reread the image and copy into the prompt what it invented
that you want to keep.** A vague prompt leaves the model a freedom that sometimes produces
better than what was asked; that freedom has no memory.

**A regeneration never looks like the previous one.** There is no seed. To
evolve an existing image, use `edit` on the file, never `generate` with
a slightly modified prompt.

**A charte that contradicts the content does not only break the colour.** Measured on 2026-09-08
on a slide whose content imposed "toutes les icônes en gris clair, non négociable"
while the charte copied below said "icône en magenta". The model followed the
second, and along the way it **removed the large column icons, moved the labels
under the icons and drew a wrong symbol**. One corrected line put everything right,
without touching anything else. So: **reread the concatenation content + charte looking
for two opposite orders, before blaming the model.** A contradiction does not produce an
error, it produces an arbitrary choice whose effects spread.

**A bare ban does not get through, a ban with a reason does.** "No arrows on this
slide" was ignored twice in a row. The same instruction rewritten saying *why*
it is wrong got through at the first go: "il n'y a NI flèche NI connecteur entre les
cartes ; ces cinq cartes sont cinq préoccupations indépendantes, pas une séquence ; relier
l'une à l'autre est faux sur cette image". State the ban, the reason, and what would be
wrong.

**The direction of arrows is never a given.** Measured twice: input arrows that
left the central block towards the sources, against the reading direction. Write where the
tip is, and what the reverse would mean: "la pointe est du côté du bloc central ; une
flèche qui repart vers GitHub est fausse". Same remark for arrows that float
without being attached: require that they start from an edge and end on an edge.

**Have it spell the word it mangles.** A model that writes "Base de donées" is not fixed
by repeating the label. It is fixed by spelling it in the prompt: "spelled
d-o-n-n-e-e-s, with two letters n". Checked on 2026-09-08.

**It does not only invent a title, it invents section overlines.** On a slide that
asked for three cards and three blocks, it topped each one with a word of its own: STRUCTURER,
ORGANISER, DISTRIBUER, INGESTER, TRANSFORMER, VALORISER. Plausible, never asked for, and
one of them wrong. The fix is the same as for the title: name explicitly what must
appear, and write that no word is placed above a card.

**Never have it draw a brand logo.** It always comes out approximate, and a
wrong logo on an internal slide is worse than no logo. Leave the space empty, and tell the
requester to paste the real one there. Also applies to product logos: GitHub gets through, Jira
comes out as a generic board.

**On MAI, a common French word can be mangled one time out of two, and spelling it does not
save it.** Measured on 2026-09-18 on four generations of the same infographic
(SEP-2640, main-levee charte): "dossier" came out "doissier" two times out of four, with
and without the spelling line "d-o-s-s-i-e-r"; "utilisateur" came out "utilsiteur" then
"utiisituur", the spelling having made it worse. What worked: replace the fragile word with
a shorter word when the meaning allows it ("vous validez" for "l'utilisateur valide"),
and run `-n 2` rather than chaining regenerations one by one, since each image
is an independent draw on each word. On this test, one variant out of two came out
with no mistake. Reread each word at zoom on each variant, the mistake moves from one
image to the next.

**Grafting an isolated element from one draw onto another works, and costs zero.** Measured on
2026-09-21 on the infographic "feedback loop" (main-levee charte, `-n 2` twice):
first batch, "regarde" came out "regare" on both draws; second batch with the word
replaced, "sinon" came out "sonon" on both, whereas it was right on the four
previous draws. Each image is an independent draw on each word, and the mistake
moves. Rather than a fifth call, take the correct object from another draw of the
same charte (here the post-it): cut it out from its background with `-fuzz 6% -transparent
<crème>`, fill the holes of the mask (`-morphology Close Disk:7`), erase the old object
with a flat area of the background colour, then `-compose Over`. Invisible at zoom on a cream background,
because both images come from the same charte. Only works for an object placed on a
plain background: a panel inserted in a grid cannot be grafted.

**On MAI, the 1024x1024 square comes out less sharp than the 1376x768, and the text suffers.**
Measured on 2026-09-21 on nine infographics of the same charte: the four at 1376x768
came out sharp and exact at the first go, three of the five at 1024x1024 came out
blurry, with a distorted word ("runnabe") then a whole card in gibberish at the second
attempt. Redone at 1376x768 with the layout turned horizontal, they
came out clean. Same number of pixels, different result: prefer 16:9 and lay
the layout down, rather than the square.

**An ordinary word can stumble like a glued identifier.** "runnable" came out
"runnabe" then "runnabla" on two generations. When a word resists twice,
replace it with a synonym that the source document also uses ("local agent" here),
rather than rerunning it a third time.

**A dense slide with four cards of four paragraphs needs about ten draws on
MAI.** Measured on 2026-09-22 on a four-card photo slide (charte recorded from a document, 1376x768,
about 330 words): thirteen draws before an image with no mistake, each draw carrying one to
four wrong letters, never in the same place. Two useful findings. First, **the densest
card fails every time**, here the bottom left one with its title on two lines:
"chaleur" came out "chaleut" there while it was right in the neighbouring card; shortening
its title and its sentences settled the case, not spelling. Next, the words that stumbled
at least twice and what replaced them: "mur" ("muir") by "cloison" or "paroi",
"pour" ("paur") phrased differently, "bouclier" ("bouclair") by "barrière",
"journée" ("duriée") by "jour et nuit", "aucun" ("anvun") by "pas de", "rien"
("rian") removed, "retient" ("retaint") removed, "Dépoussiérer" by "Nettoyer",
"diffusion", "convection" and "derrière" removed or replaced by "au dos".
"thermostatiques" and "Thermostat" come out right one time out of two, with or without
spelling: they are kept, and you draw with `-n 3`.
