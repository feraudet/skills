# parallel

Le skill `/parallel` prend les tâches en cours et à venir d'un projet (conversation, `tasks.md`, changes OpenSpec, agents, worktrees) et trouve celles qui ne dépendent de rien. Il les lance en parallèle, vague par vague, avec un sous-agent et un worktree Git par flux.

## Quand l'utiliser

- Un projet a plusieurs tâches indépendantes qui attendent d'être traitées une par une.
- Il faut savoir ce qui peut avancer en même temps avant de lancer le travail.

## Ce qu'il produit

- Un plan en vagues, avec au plus 10 sous-agents par vague.
- Un tableau final avec la preuve de chaque tâche terminée.

## Installer

En une étape (Claude Code 2.1.275 ou plus récent) :

```text
/plugin install parallel --marketplace feraudet/skills
```

En deux étapes :

```text
/plugin marketplace add feraudet/skills
/plugin install parallel@feraudet
```

## Prérequis

- `git`.
- `gh`, facultatif, pour les PR et la CI.
- Le plugin superpowers et Serena, facultatifs.
