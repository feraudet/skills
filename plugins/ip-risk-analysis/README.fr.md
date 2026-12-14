# ip-risk-analysis

Le skill `/ip-risk-analysis` évalue le risque de conflit de marque pour un nom de projet, de produit ou de marque. Il pose d'abord des questions (secteur, territoires, type de projet), puis fait au moins 5 recherches web, dont les bases EUIPO et USPTO.

## Quand l'utiliser

- Avant de retenir un nom de projet, de produit ou de marque.

## Ce qu'il produit

Un fichier `risques-ip.md` avec un niveau de risque par marque proche, les sources et 3 ou 4 options.

## Installer

En une étape (Claude Code 2.1.275 ou plus récent) :

```text
/plugin install ip-risk-analysis --marketplace feraudet/skills
```

En deux étapes :

```text
/plugin marketplace add feraudet/skills
/plugin install ip-risk-analysis@feraudet
```

## Prérequis

- Les outils `WebSearch` et `AskUserQuestion` de Claude Code.

## Limites

- C'est une analyse préliminaire, qui ne remplace pas un avocat.
