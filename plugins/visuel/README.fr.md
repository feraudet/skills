# visuel

Le skill `/visuel` rend une idée visible par l'API d'images. Il propose huit raccourcis : flowchart, blueprint, timeline, beforeafter, annotated, storyboard, comicstrip, promptupgrade.

## Quand l'utiliser

- Pour montrer une séquence, un système ou une décision.
- Quand une faute de libellé dans l'image n'est pas grave.

## Ce qu'il produit

- Une image PNG, avec une charte fixe.
- La liste des libellés à relire.

Coût indicatif : environ 0,20 € par image.

## Installer

En une étape (Claude Code 2.1.275 ou plus récent) :

```text
/plugin install visuel --marketplace feraudet/skills
```

En deux étapes :

```text
/plugin marketplace add feraudet/skills
/plugin install visuel@feraudet
```

## Prérequis

- Le plugin `infographie`.
- `OPENAI_API_KEY`, ou `AZURE_API_KEY` et `AZURE_IMAGE_ENDPOINT`.
