---
title: "JIVE"
description: "JIVE is a mono-repository that stores a collection of components aimed at automating aspects of the RQA dataset review and validation process."
---

**JIVE** est une collection d'outils visant à automatiser certains aspects du processus d'examen et de validation des ensembles de données RQA. La documentation présentée sur ce site ne couvre que les composants avec lesquels les utilisateurs sont susceptibles d'interagir directement. Pour consulter l'ensemble des composants, visitez la [page Github du projet](https://github.com/impact-initiatives/jive).


## Argus
[Argus](./argus/) est un framework Python conçu pour permettre l'examen et la validation de différents ensembles de données Excel par rapport aux normes minimales RQA. Il a été intégré dans plusieurs projets, notamment [Hermes](./hermes/) et le [worker de validation Jira](https://github.com/impact-initiatives/jive/tree/main/workers/validator).

## Hermes
[Hermes](./hermes/) est une application web frontend multilingue pour le framework de validation [Argus](./argus/). Elle permet aux utilisateurs d'exécuter facilement, de manière ad hoc, les vérifications propres aux programmes et aux ensembles de données intégrées dans [Argus](./argus/), avant de soumettre un ensemble de données à RQA pour tout processus formel d'examen.

## Problèmes et retours
Les problèmes peuvent être consultés et signalés sur la [page Github](https://github.com/impact-initiatives/jive/issues).