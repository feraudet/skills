# ux-humain

Le skill `/ux-humain` parcourt une app mobile (iOS, Android, Flutter, React Native) écran par écran, à la place de trois personas : premier usage, usage quotidien pressé, usage empêché. Il relève les frictions prouvées, applique les corrections choisies, puis refait le parcours pour vérifier.

## Quand l'utiliser

- Pour une review UX d'un écran, d'un parcours ou de toute l'app.

## Ce qu'il produit

- Un tableau des frictions prouvées, classées par gravité, fréquence et coût.
- Les cinq corrections à faire d'abord.
- Les questions de fond.

## Installer

En une étape (Claude Code 2.1.275 ou plus récent) :

```text
/plugin install ux-humain --marketplace feraudet/skills
```

En deux étapes :

```text
/plugin marketplace add feraudet/skills
/plugin install ux-humain@feraudet
```

## Prérequis

- Aucun.
- Des captures de simulateur ou d'émulateur sont conseillées. Sinon, le skill travaille sur des images de test ou sur le code.
