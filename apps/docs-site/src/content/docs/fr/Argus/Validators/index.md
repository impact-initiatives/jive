---
title: "Validators"
description: "Voici un aperçu des règles de validation qui ont été implémentées. L'implémentation de ces règles se trouve dans validators/commonvalidators ou sous…"
---

Voici un aperçu des règles de validation qui ont été implémentées. L'implémentation de ces règles se trouve dans `validators/common_validators` ou sous `validators/programme_type` pour les contrôles propres à un programme comme `jmmi`, au sein du dépôt Argus.

Les règles de validation sont conçues pour être exécutées indépendamment. Cela peut entraîner un certain chevauchement entre les contrôles de validation et générer des messages de validation en double. Par exemple, si une feuille est attendue par plusieurs règles mais est introuvable, une erreur sera générée pour chaque règle ne pouvant pas trouver cette feuille.

Chaque contrôle d'une règle au sein d'un validateur renvoie un message de résultat et une sévérité associée. La plupart des messages de validation signalant un résultat avec une sévérité `error` ou `warning` fournissent des détails supplémentaires. Cela peut inclure une liste des enregistrements non conformes, une liste des feuilles manquantes, etc.
