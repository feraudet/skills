# infographie

Le skill `/infographie` produit des infographies et des jeux de slides par trois voies : génération d'image (Azure MAI ou OpenAI), voie hybride (illustrations générées et texte SVG exact), moteur YAML sans modèle. Il fournit 37 chartes visuelles avec aperçus, et des règles de prompt et de relecture (accents, retouches).

## Quand l'utiliser

- Pour une illustration destinée à des humains : chaîne d'étapes, comparaison, schéma pédagogique, slide.
- Pas pour un diagramme technique versionné.

## Ce qu'il produit

- Un PNG.
- En voie hybride : SVG, PDF vectoriel et PNG @2x.

## Installer

En une étape (Claude Code 2.1.275 ou plus récent) :

```text
/plugin install infographie --marketplace feraudet/skills
```

En deux étapes :

```text
/plugin marketplace add feraudet/skills
/plugin install infographie@feraudet
```

## Prérequis

- Python 3.10+ avec `pip install -r requirements.txt` (Pillow, numpy, opencv-python, PyYAML).
- `rsvg-convert` et ImageMagick 7 pour la voie hybride.
- Chromium pour le moteur.
- `AZURE_API_KEY` et `AZURE_IMAGE_ENDPOINT` (`AZURE_IMAGE_MODEL` facultatif), ou `OPENAI_API_KEY`.

## Limites

- Les exemples hybrides demandent d'abord de générer une planche d'illustrations.
- Certaines polices et certains chemins sont ceux de macOS.
- `setup-key.sh` ne marche que sous macOS et pour OpenAI.
- Les icônes AWS et Azure ne sont pas fournies (licences des éditeurs).
- La galerie des chartes (`scripts/galerie.py`) affiche quelques labels en français. Le texte des images et des decks suit la langue de l'utilisateur ; les étapes de relecture du français ne s'appliquent qu'au contenu en français.
