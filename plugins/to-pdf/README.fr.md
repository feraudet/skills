# to-pdf

Le skill `/to-pdf` convertit un fichier Markdown, HTML ou texte en PDF. Il corrige le Markdown avant Pandoc (listes collées au paragraphe), sans toucher au fichier source.

## Quand l'utiliser

- Pour sortir un PDF propre à partir d'un fichier Markdown, HTML ou texte.
- Pour garder le même style d'un export à l'autre sur un même fichier.

## Ce qu'il produit

- Un PDF dans l'un des 4 styles : professionnel, technique, minimal, rapport.
- Le style choisi, gardé par fichier dans `.pdf-config.json`.

Moteur conseillé : Chrome (impression sans interface). Pandoc avec LaTeX reste possible.

## Installer

En une étape (Claude Code 2.1.275 ou plus récent) :

```text
/plugin install to-pdf --marketplace feraudet/skills
```

En deux étapes :

```text
/plugin marketplace add feraudet/skills
/plugin install to-pdf@feraudet
```

## Prérequis

- `pandoc`.
- Chrome ou Chromium.
- `python3`.
- `xelatex` ou `wkhtmltopdf` pour la voie LaTeX.
