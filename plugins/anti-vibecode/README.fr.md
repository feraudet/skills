# anti-vibecode

Le skill `/anti-vibecode` repère et corrige les 43 réglages par défaut qui donnent à un site un air « fait par l'IA » : dégradé violet, boutons indigo, bento, verre dépoli, étoiles « IA », compteurs gonflés, absence de mentions légales.

La liste de signes est inspirée d'une source publique, créditée dans le skill.

## Quand l'utiliser

- Avant de construire un site : mode `regles`.
- Pour un rapport seul sur un site existant : mode `audit`.
- Pour corriger : mode `corrige`, qui traite le manquant d'abord, sans contenu inventé.

## Ce qu'il produit

- Une liste ✓/✗ par signe, avec fichier:ligne et la correction.
- Un score sur 43.

Un scanner Python repère seul 36 signes dans le code. Les autres se jugent sur la page rendue (320 px, zoom 200 %, focus, contraste, mouvement réduit).

## Installer

En une étape (Claude Code 2.1.275 ou plus récent) :

```text
/plugin install anti-vibecode --marketplace feraudet/skills
```

En deux étapes :

```text
/plugin marketplace add feraudet/skills
/plugin install anti-vibecode@feraudet
```

## Prérequis

- Python 3, sans dépendance.
- En option, un navigateur piloté (Claude in Chrome, MCP Playwright).

## Limites

- Le scanner `scripts/scan.py` affiche ses messages et les noms des signes en français. Claude les traduit dans son rapport quand l'utilisateur parle une autre langue.
