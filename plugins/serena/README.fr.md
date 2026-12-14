# serena

Trois skills pour Serena, le serveur MCP d'outils sémantiques de code : `/serena-doctor`, `/serena-onboard` et `/serena-memories`. Ils couvrent le diagnostic d'une installation, le premier passage sur un projet et l'entretien des mémoires.

## Quand l'utiliser

- `/serena-doctor` : les outils Serena répondent « No active project » ou à vide.
- `/serena-onboard` : premier passage sur un projet.
- `/serena-memories` : après un refactoring, quand les mémoires ne correspondent plus au code.

## Ce qu'il produit

- `/serena-doctor` : un diagnostic en 6 étapes (projet actif, enregistrement MCP, hooks, serveur de langage, cache, version), avec la commande corrective de chaque étape.
- `/serena-onboard` : l'index, l'activation, l'initialisation des mémoires et l'onboarding. Il ne garde en mémoire que ce qui coûte cher à redécouvrir.
- `/serena-memories` : des mémoires à jour. Il vérifie les références, confronte chaque mémoire au code, puis corrige, supprime ou renomme.

## Installer

En une étape (Claude Code 2.1.275 ou plus récent) :

```text
/plugin install serena --marketplace feraudet/skills
```

En deux étapes :

```text
/plugin marketplace add feraudet/skills
/plugin install serena@feraudet
```

## Prérequis

- Serena (`uv tool install -p 3.13 serena-agent`), enregistré comme MCP dans Claude Code sous le nom `serena`.
- `uv`, `git` et `jq`.
- Le serveur de langage du projet.
