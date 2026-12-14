# prez

Le skill `/prez` prépare une présentation orale de 3 à 6 slides. Chaque slide est une image générée. Les notes d'orateur sont à côté de l'image, jamais dessus.

## Quand l'utiliser

- Pour un sujet à présenter à l'oral, avec peu de slides et des notes d'orateur.

## Ce qu'il produit

- `atelier.html` : relecture, notes, prompts, variantes.
- `prez.html` : projection plein écran.

Une slide se régénère seule, sans refaire les autres.

## Installer

En une étape (Claude Code 2.1.275 ou plus récent) :

```text
/plugin install prez --marketplace feraudet/skills
```

En deux étapes :

```text
/plugin marketplace add feraudet/skills
/plugin install prez@feraudet
```

## Prérequis

- Le plugin `infographie`.
- Une clé d'API d'images : `AZURE_API_KEY` et `AZURE_IMAGE_ENDPOINT`, ou `OPENAI_API_KEY`.
- Python 3.
- ImageMagick.

## Limites

- Les boutons et les textes d'aide de la page d'atelier HTML (`templates/atelier.html`) sont en français. Les slides et les notes d'orateur suivent la langue choisie au départ.
