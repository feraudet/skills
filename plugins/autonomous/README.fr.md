# autonomous

Le skill `/autonomous` liste ce qui bloquera Claude avant la fin de l'objectif en cours : autorisations, secrets, connexions, décisions. Les questions d'autorisation sont posées en une fois, au lieu d'interrompre le travail à chaque étape.

## Quand l'utiliser

- Avant de laisser Claude avancer seul sur un objectif long.
- Pour savoir jusqu'à quelle étape il peut aller sans intervention.

## Ce qu'il produit

- Un tableau « étape à venir, blocage, catégorie, ce qu'il faut ».
- Le classement de chaque action en cinq catégories : déjà autorisée, autorisation permanente possible, action que seul l'utilisateur peut faire, toujours à confirmer, décision de conception.
- L'étape jusqu'à laquelle Claude peut aller seul.
- Les réponses, enregistrées dans le plan ou la memory du projet. La valeur d'un secret n'est jamais enregistrée.

## Installer

En une étape (Claude Code 2.1.275 ou plus récent) :

```text
/plugin install autonomous --marketplace feraudet/skills
```

En deux étapes :

```text
/plugin marketplace add feraudet/skills
/plugin install autonomous@feraudet
```

## Prérequis

- Aucun outil obligatoire.
