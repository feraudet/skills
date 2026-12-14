# legal-doc

Le skill `/legal-doc` transforme un Markdown en HTML au style juridique : Times New Roman, A4 centré, sections numérotées, prêt pour l'impression en PDF. Il empêche tableaux et schémas de dépasser de la page A4.

## Quand l'utiliser

- Pour un document formel ou juridique écrit en Markdown, à imprimer en PDF.

## Ce qu'il produit

- Un fichier HTML avec une table des matières sur 1 à 4 niveaux (2 par défaut).
- Un `INSTRUCTIONS_PDF.md` qui explique l'impression en PDF depuis le navigateur.

## Installer

En une étape (Claude Code 2.1.275 ou plus récent) :

```text
/plugin install legal-doc --marketplace feraudet/skills
```

En deux étapes :

```text
/plugin marketplace add feraudet/skills
/plugin install legal-doc@feraudet
```

## Prérequis

- `pandoc` 2.19 ou plus.
- `python3`.
- Un navigateur.

## Limites

- Le SKILL.md de ce skill est en anglais.
