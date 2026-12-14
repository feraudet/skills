# optimize

Le skill `/optimize` mesure où est passé le temps d'un travail récent : un change, une PR ou une session. Il regarde les tests, les sous-agents, les reviews et les attentes, puis propose des remèdes chiffrés.

## Quand l'utiliser

- Un travail a semblé trop long.

## Ce qu'il produit

- Un tableau des postes, en minutes et avec preuves.
- Des remèdes chiffrés.
- Les remèdes retenus, écrits dans la memory ou la config du repo.

## Installer

En une étape (Claude Code 2.1.275 ou plus récent) :

```text
/plugin install optimize --marketplace feraudet/skills
```

En deux étapes :

```text
/plugin marketplace add feraudet/skills
/plugin install optimize@feraudet
```

## Prérequis

- `git`.
- `gh`, pour les PR et les runs.

## Limites

- Les remèdes sur les tests visent surtout pytest.
