# reask

Le skill `/reask` annule la réponse donnée à une question `AskUserQuestion` et repose la même question, avec les mêmes options et les mêmes aperçus. Elle garde sa formulation d'origine. L'ancien choix est marqué dans la langue de l'utilisateur : « (choix précédent) » en français.

Avant de reposer la question, il arrête le travail lancé sur l'ancienne réponse (sous-agents, tâches de fond).

## Quand l'utiliser

- Après un mauvais choix : `/reask`, « je change d'avis », « annule mon choix ».
- Pour revenir sur une autre question que la dernière : un argument la désigne (`/reask le choix du port`).

## Ce qu'il produit

- L'inventaire de ce que l'ancienne réponse a déclenché, en trois groupes : local réversible (fichiers, notes), local engagé (commit, paquet installé), externe (push, PR, message).
- La même question, reposée à l'identique.
- Si la nouvelle réponse est la même, rien n'est défait.
- Sinon, le skill défait seul le local réversible, demande avant tout revert, et ne touche jamais seul aux actions externes.

## Installer

En une étape (Claude Code 2.1.275 ou plus récent) :

```text
/plugin install reask --marketplace feraudet/skills
```

En deux étapes :

```text
/plugin marketplace add feraudet/skills
/plugin install reask@feraudet
```

## Prérequis

- Claude Code avec les outils `AskUserQuestion`, `TaskStop` et `SendMessage`.
- `jq`, seulement après une compaction du contexte.

## Limites

- Le filtre `jq` lit le transcript de session, dont le format dépend de la version de Claude Code.
