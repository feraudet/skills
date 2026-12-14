# go-to-home

Deux skills pour fermer le laptop sans perdre le travail en cours. `/go-to-home [heure]` demande à toutes les sessions Claude Code locales de se mettre en pause proprement avant l'heure de départ. `/back-to-home` relance chaque session à son point de reprise.

## Quand l'utiliser

- Avant de partir, maintenant ou à une heure donnée : `/go-to-home` ou `/go-to-home [heure]`.
- Au retour, pour reprendre toutes les sessions : `/back-to-home`.

## Ce qu'il produit

- Le point de reprise de chaque session, collecté dans un fichier d'état JSON (`home-mode.json` dans le dossier de configuration de Claude Code).
- Un tableau des sessions, et le moment où le laptop peut être fermé.
- Au retour, la relance de chaque session, après vérification de l'état réel et des connexions expirées (SSO, tokens).

## Installer

En une étape (Claude Code 2.1.275 ou plus récent) :

```text
/plugin install go-to-home --marketplace feraudet/skills
```

En deux étapes :

```text
/plugin marketplace add feraudet/skills
/plugin install go-to-home@feraudet
```

## Prérequis

- Les outils `ListAgents` et `SendMessage` (avec `notify_when_idle`) de Claude Code.
- `date`.
- Variable facultative : `CLAUDE_CONFIG_DIR`.

## Limites

- Les états de session cités sont ceux de la version actuelle de Claude Code.
