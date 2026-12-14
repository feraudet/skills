# feraudet/skills

Version française : [README.fr.md](README.fr.md)

A collection of Claude Code skills, distributed as a Claude Code plugin marketplace. Each plugin has its own page on the site https://skills.feraudet.com/.

The skills (`SKILL.md` files) are written in English. The site is in English (default) and in French: English pages are under `https://skills.feraudet.com/en/<page>/`, French pages under `https://skills.feraudet.com/fr/<page>/`.

## Install

```text
/plugin marketplace add feraudet/skills
/plugin install <plugin>@feraudet
```

Replace `<plugin>` with the name of a plugin from the tables below.

## Plugins

### Parallel sessions

| Plugin | What it does |
|---|---|
| [reask](https://skills.feraudet.com/en/reask/) | Cancels the answer given to an `AskUserQuestion` question and asks the same question again. |
| [wrong-window](https://skills.feraudet.com/en/wrong-window/) | Forwards a message typed in the wrong window to the right session. |
| [go-to-home](https://skills.feraudet.com/en/go-to-home/) | Pauses all local sessions before you close the laptop, then restarts them when you are back. |
| [parallel](https://skills.feraudet.com/en/parallel/) | Runs in parallel the tasks of a project that depend on nothing, with one subagent and one Git worktree per stream. |
| [optimize](https://skills.feraudet.com/en/optimize/) | Measures where the time of a recent piece of work went and proposes costed fixes. |
| [autonomous](https://skills.feraudet.com/en/autonomous/) | Lists what will block Claude before the end of the current objective. |

### Quality

| Plugin | What it does |
|---|---|
| [anti-vibecode](https://skills.feraudet.com/en/anti-vibecode/) | Finds and fixes the 43 default settings that make a site look "AI-made". |
| [serena](https://skills.feraudet.com/en/serena/) | Diagnoses Serena, prepares a project for its first run and maintains its memories. |
| [ux-humain](https://skills.feraudet.com/en/ux-humain/) | Does the UX review of a mobile app, screen by screen, in the place of three personas. |

### Visual

| Plugin | What it does |
|---|---|
| [deck-explorable](https://skills.feraudet.com/en/deck-explorable/) | Builds an HTML deck that you present with the arrow keys and explore by clicking. |
| [prez](https://skills.feraudet.com/en/prez/) | Prepares an oral presentation of 3 to 6 slides, where each slide is a generated image. |
| [visuel](https://skills.feraudet.com/en/visuel/) | Makes an idea visible through the image API, with eight shortcuts (flowchart, timeline, storyboard...). |
| [infographie](https://skills.feraudet.com/en/infographie/) | Produces infographics and slide sets, with or without an image model. |

### Documents

| Plugin | What it does |
|---|---|
| [to-pdf](https://skills.feraudet.com/en/to-pdf/) | Converts a Markdown, HTML or text file to PDF, with 4 styles. |
| [legal-doc](https://skills.feraudet.com/en/legal-doc/) | Turns a Markdown file into legal-style HTML, ready to print as PDF. |
| [ip-risk-analysis](https://skills.feraudet.com/en/ip-risk-analysis/) | Assesses the risk of a trademark conflict for a project, product or brand name. |
| [tableau-de-bord](https://skills.feraudet.com/en/tableau-de-bord/) | Publishes the dashboard of a repo as a private claude.ai Artifact. |

## How this repo is maintained

Each skill starts as a personal skill.

Before publication, it is reworked to run on anyone's machine: no machine-specific paths, and machine-specific values move to environment variables. It is then checked by gitleaks and by a search for personal data.

The CI runs these checks again and publishes the site to GitHub Pages.

## License

MIT, see `LICENSE`.
