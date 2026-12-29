---
title: "Contrôle des options d'enquête"
description: "De nombreuses valeurs des jeux de données proviennent de listes de l'enquête Kobo. Elles sont reflétées dans la feuille survey par des questions…"
---

De nombreuses valeurs des jeux de données proviennent de listes de l'enquête Kobo. Elles sont reflétées dans la feuille `survey` par des questions `select_one` ou `select_multiple` et disposent d'options correspondantes dans la feuille `choices`.

Les réponses aux questions `select_multiple` sont également exportées sous forme de colonnes binaires reflétant les différentes options. Par exemple, si la colonne `fruit` a les options `apple, mango` dans la feuille `choices`, l'export de données comportera les colonnes `fruit, fruit.apple, fruit.mango`, avec `fruit.apple` et `fruit.mango` contenant des valeurs de `0`, `1`, ou rien, selon la réponse à l'enquête.

**Implémentation** : `common_validators/survey_choices_validator.py`

**Nom de la règle :** `SurveyChoicesCheck`

#### Contrôle 1

Vérifie que les valeurs de `clean_data` disposent d'une valeur correspondante dans la feuille `choices` lorsqu'elles proviennent de questions Kobo `select_one` ou `select_multiple`.

Renvoie une `error` si des valeurs sont introuvables dans la feuille `choices`.

#### Contrôle 2

Vérifie que toute question listée dans la feuille `survey` comme `select_one` ou `select_multiple` dispose d'options listées dans la feuille `choices`.

Renvoie une `error` si une question n'a aucune option dans la feuille `choices`.

#### Contrôle 3

Vérifie que les colonnes binaires d'une question `select_multiple` contiennent des valeurs valides : `0`, `1`, ou vide (s'il n'y a pas de réponse dans la colonne parente).

Renvoie une `error` si une colonne binaire contient une valeur invalide.

#### Contrôle 4

Vérifie que les valeurs des colonnes binaires d'une question `select_multiple` reflètent la valeur de la colonne parente. Par exemple, si la colonne `fruit` contient `apple`, alors la valeur de la colonne `fruit.apple` doit être `1`. Ce contrôle fonctionne dans les deux sens.

Renvoie une `error` en cas d'incohérence entre une colonne binaire et une colonne parente.
