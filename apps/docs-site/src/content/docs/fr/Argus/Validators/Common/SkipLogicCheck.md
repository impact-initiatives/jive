---
title: "Contrôle de la logique de saut"
description: "Certaines questions d'enquête contiennent une logique de saut qui détermine quand une question est affichée ou masquée."
---

Certaines questions d'enquête contiennent une logique de saut qui détermine quand une question est affichée ou masquée.

Remarque : les références de colonnes entre feuilles ne sont prises en charge que lorsqu'une feuille enfant référence une colonne d'une feuille parente.

**Implémentation** : `common_validators/skip_logic_validator.py`

**Nom de la règle :** `SkipLogicCheck`

#### Contrôle 1

Vérifie si des questions d'enquête qui ont été masquées contiennent une réponse.

Renvoie une `error` si des valeurs sont trouvées.

#### Contrôle 2

Vérifie si des questions d'enquête affichées grâce à la logique de saut ne contiennent pas de réponse alors que la question est marquée comme obligatoire.

Renvoie une `error` si des valeurs vides sont trouvées.

#### Contrôle 3

Vérifie si des expressions de logique de saut ne peuvent pas être validées. Cela survient le plus souvent si :

- une colonne référencée se trouve dans une autre feuille
- le nom d'une colonne de l'enquête a été modifié mais les références à cette colonne dans la logique de saut n'ont pas été mises à jour
- une fonction n'est pas prise en charge
- il y a des problèmes lors de la conversion de la logique de saut Kobo en code Python

Renvoie un `warning` si des expressions n'ont pas pu être converties.
