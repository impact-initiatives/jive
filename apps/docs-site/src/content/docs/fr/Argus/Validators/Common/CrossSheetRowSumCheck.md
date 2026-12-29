---
title: "Contrôle de la somme des lignes entre feuilles"
description: "Toutes les lignes retirées d'un jeu de données doivent pouvoir être justifiées."
---

Toutes les lignes retirées d'un jeu de données doivent pouvoir être justifiées.

**Implémentation** : `common_validators/cross_sheet_row_sum_check_validator.py`

**Nom de la règle :** `CrossSheetRowSumCheck`

#### Contrôle 1

Vérifie si le nombre d'enregistrements dans `raw_data` est égal à la somme des enregistrements de `clean_data` et de `deletion_log`. Dans le cas des boucles, lorsque la feuille enfant n'a pas son propre `deletion_log`, un enregistrement du `deletion_log` peut représenter la suppression de plusieurs enregistrements enfants ; l'enregistrement du `deletion_log` est donc rattaché au parent de l'enfant afin d'obtenir un comptage exact des enregistrements enfants supprimés.

Renvoie une `error` s'il y a une différence.
