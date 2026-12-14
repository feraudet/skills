# wrong-window

Le skill `/wrong-window` transmet à la bonne session Claude Code un message tapé dans la mauvaise fenêtre. La session qui l'a reçu par erreur oublie ensuite le message et reprend la tâche en cours.

## Quand l'utiliser

- Un message est parti dans la mauvaise session : `/wrong-window`, « mauvaise session », « pas pour toi ».

## Ce qu'il produit

- Une proposition des 3 sessions les plus probables, trouvées par `ListAgents`.
- L'envoi du texte exact à la session choisie, par `SendMessage`.
- Une copie du texte dans le presse-papiers (macOS, Linux, Windows).

## Installer

En une étape (Claude Code 2.1.275 ou plus récent) :

```text
/plugin install wrong-window --marketplace feraudet/skills
```

En deux étapes :

```text
/plugin marketplace add feraudet/skills
/plugin install wrong-window@feraudet
```

## Prérequis

- Les outils `ListAgents`, `SendMessage` et `AskUserQuestion` de Claude Code.
- Un outil de presse-papiers.

## Limites

- Une session hors ligne ne reçoit rien.
- La session cible voit un message d'une autre session, pas de l'utilisateur. Elle peut demander confirmation.
