---
title: "JIVE"
description: "Documentation de JIVE, l'outil de révision et de validation des jeux de données RQA."
---

JIVE fournit les outils utilisés pour réviser et valider les jeux de données par rapport aux normes minimales RQA.

**Pour valider un jeu de données**, ouvrez `Hermes` : importez votre fichier Excel, lancez la validation et consultez les résultats. Commencez par [Comment valider un jeu de données](/jive/fr/hermes/guides/how-to-validate-a-dataset/).

## Hermes

Une application web multilingue permettant d'exécuter les validations Argus de manière ponctuelle, avant de soumettre un jeu de données à RQA pour une révision formelle. → [Hermes](/jive/fr/hermes/)

## Argus

Un framework Python qui révisе et valide les jeux de données basés sur Excel par rapport aux normes minimales RQA. Argus alimente [Hermes](/jive/fr/hermes/) et le [Jira validation worker](https://github.com/impact-initiatives/jive/tree/main/workers/validator). → [Argus](/jive/fr/argus/)

## À propos de ce projet

JIVE est un monorepo regroupant une collection de composants destinés à automatiser le processus de révision et de validation des jeux de données RQA. Cette documentation couvre uniquement les composants avec lesquels les utilisateurs interagissent directement ; la collection complète est disponible sur la [page GitHub du projet](https://github.com/impact-initiatives/jive).

## Problèmes et retours

Signalez les problèmes ou faites part de vos retours sur [GitHub Issues](https://github.com/impact-initiatives/jive/issues).
