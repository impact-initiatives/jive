---
title: "Contrôle des feuilles en double"
description: "Chaque feuille de schéma du jeu de données ne doit correspondre qu'à une seule feuille Excel. Des correspondances multiples peuvent survenir si la…"
---

Chaque feuille de schéma du jeu de données ne doit correspondre qu'à une seule feuille Excel. Des correspondances multiples peuvent survenir si la correspondance approximative (fuzzy matching) est utilisée.

Si une feuille de schéma inclut un `matching_term`, il est possible qu'elle soit associée à plusieurs fichiers Excel. Il s'agit d'un comportement attendu, ces correspondances ne sont donc pas incluses dans cette règle. Par exemple, les soumissions `analysis` s'attendent à une feuille `analysis_table`, mais il peut y avoir plusieurs feuilles d'analyse ; ces correspondances sont donc effectuées sur la base de la présence du terme `analysis` dans le nom de la feuille. Toutes les feuilles Excel correspondantes sont associées à cette unique feuille de schéma.

**Implémentation** : `common_validators/duplicate_sheet_match_validator.py`

**Nom de la règle :** `DuplicateSheetMatchCheck`

#### Contrôle 1

Vérifie si une feuille de schéma du jeu de données a été associée à plusieurs feuilles Excel.

Renvoie une `error` si une feuille a été associée plusieurs fois.
