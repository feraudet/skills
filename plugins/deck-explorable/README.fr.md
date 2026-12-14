# deck-explorable

Le skill `/deck-explorable` construit un deck HTML qu'on présente aux flèches et qu'on explore en cliquant sur des pages de détail, avec un fil d'Ariane et un plan.

## Quand l'utiliser

- Pour une présentation qui doit servir de référence après la réunion.

## Ce qu'il produit

Un seul fichier `dist/deck.html` autonome, images incluses. Un contrôle refuse script, iframe, liens externes non https et images hors du deck.

## Installer

En une étape (Claude Code 2.1.275 ou plus récent) :

```text
/plugin install deck-explorable --marketplace feraudet/skills
```

En deux étapes :

```text
/plugin marketplace add feraudet/skills
/plugin install deck-explorable@feraudet
```

## Prérequis

- Python 3.10 ou plus, sans dépendance.
- Un navigateur piloté, facultatif.

## Limites

- Les labels de navigation du moteur de deck (Retour, Plan, Précédent, Suivant, « Détail → ») et les messages des scripts utilitaires sont en français. Le texte des pages suit la langue de l'utilisateur.
