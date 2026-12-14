# feraudet/skills

English version: [README.md](README.md)

Une collection de skills Claude Code, distribuée comme marketplace de plugins Claude Code. Chaque plugin a sa page sur le site https://skills.feraudet.com/fr/.

Les skills sont écrits en anglais. Le site existe en anglais (langue par défaut) et en français.

## Installer

```text
/plugin marketplace add feraudet/skills
/plugin install <plugin>@feraudet
```

Remplacer `<plugin>` par le nom d'un plugin des tableaux ci-dessous.

## Plugins

### Sessions parallèles

| Plugin | À quoi il sert |
|---|---|
| [reask](https://skills.feraudet.com/fr/reask/) | Annule la réponse donnée à une question `AskUserQuestion` et repose la même question. |
| [wrong-window](https://skills.feraudet.com/fr/wrong-window/) | Transmet à la bonne session un message tapé dans la mauvaise fenêtre. |
| [go-to-home](https://skills.feraudet.com/fr/go-to-home/) | Met toutes les sessions locales en pause avant de fermer le laptop, puis les relance au retour. |
| [parallel](https://skills.feraudet.com/fr/parallel/) | Lance en parallèle les tâches d'un projet qui ne dépendent de rien, un sous-agent et un worktree Git par flux. |
| [optimize](https://skills.feraudet.com/fr/optimize/) | Mesure où est passé le temps d'un travail récent et propose des remèdes chiffrés. |
| [autonomous](https://skills.feraudet.com/fr/autonomous/) | Liste ce qui bloquera Claude avant la fin de l'objectif en cours. |

### Qualité

| Plugin | À quoi il sert |
|---|---|
| [anti-vibecode](https://skills.feraudet.com/fr/anti-vibecode/) | Repère et corrige les 43 réglages par défaut qui donnent à un site un air « fait par l'IA ». |
| [serena](https://skills.feraudet.com/fr/serena/) | Diagnostique Serena, prépare un projet à son premier passage et entretient ses mémoires. |
| [ux-humain](https://skills.feraudet.com/fr/ux-humain/) | Fait la review UX d'une app mobile, écran par écran, à la place de trois personas. |

### Visuel

| Plugin | À quoi il sert |
|---|---|
| [deck-explorable](https://skills.feraudet.com/fr/deck-explorable/) | Construit un deck HTML qu'on présente aux flèches et qu'on explore en cliquant. |
| [prez](https://skills.feraudet.com/fr/prez/) | Prépare une présentation orale de 3 à 6 slides, chaque slide étant une image générée. |
| [visuel](https://skills.feraudet.com/fr/visuel/) | Rend une idée visible par l'API d'images, avec huit raccourcis (flowchart, timeline, storyboard...). |
| [infographie](https://skills.feraudet.com/fr/infographie/) | Produit des infographies et des jeux de slides, avec ou sans modèle d'image. |

### Documents

| Plugin | À quoi il sert |
|---|---|
| [to-pdf](https://skills.feraudet.com/fr/to-pdf/) | Convertit un fichier Markdown, HTML ou texte en PDF, avec 4 styles. |
| [legal-doc](https://skills.feraudet.com/fr/legal-doc/) | Transforme un Markdown en HTML au style juridique, prêt pour l'impression en PDF. |
| [ip-risk-analysis](https://skills.feraudet.com/fr/ip-risk-analysis/) | Évalue le risque de conflit de marque pour un nom de projet, de produit ou de marque. |
| [tableau-de-bord](https://skills.feraudet.com/fr/tableau-de-bord/) | Publie le tableau de bord d'un repo en Artifact claude.ai privé. |

## Comment ce repo est tenu

Chaque skill est d'abord un skill personnel.

Avant publication, il est remanié pour marcher chez n'importe qui : pas de chemin de poste, et les valeurs propres à un poste passent en variables d'environnement. Il est ensuite contrôlé par gitleaks et par une recherche de données personnelles.

La CI refait ces contrôles et publie le site sur GitHub Pages.

## Licence

MIT, voir `LICENSE`.
