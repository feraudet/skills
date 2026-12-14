# tableau-de-bord

Le skill `/tableau-de-bord` publie le tableau de bord d'un repo en Artifact claude.ai privé. Il montre l'avancement des specs (superpowers, OpenSpec, plans déclarés), les documents, et le fil des commits, des PR et du journal. La mise à jour se fait à la demande par `/tdb`, sans hook.

## Quand l'utiliser

- Pour suivre l'avancement d'un repo sur une seule page.
- Pour partager une vue filtrée avec un client.
- Pour afficher des chiffres lus en direct.

## Ce qu'il produit

- Une vue interne, en Artifact privé.
- En option, une vue client, filtrée par une liste blanche et par un contrôle des fuites (chemins, mails, hash, URL du repo, mots interdits).
- En option, une vue live : chiffres lus en direct dans un connecteur claude.ai, en lecture seule.

## Installer

En une étape (Claude Code 2.1.275 ou plus récent) :

```text
/plugin install tableau-de-bord --marketplace feraudet/skills
```

En deux étapes :

```text
/plugin marketplace add feraudet/skills
/plugin install tableau-de-bord@feraudet
```

## Prérequis

- Claude Code connecté à claude.ai avec les Artifacts, et `ArtifactData` pour la vue live.
- `git`.
- `python3` avec PyYAML.
- `gh`, facultatif.

## Limites

- Hors claude.ai, il ne fait rien.
- La vue live dépend du type d'Artifact Dashboard, en bêta.
- Les pages du tableau de bord sont en français (templates de page et scripts Python : noms des sections, domaines par défaut, titre de la page). Les messages et les questions du skill suivent la langue de l'utilisateur.
