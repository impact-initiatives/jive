---
title: "Contrôle des colonnes uniques"
description: "Certaines colonnes listées dans un schéma de jeu de données peuvent être marquées comme uniques, c'est-à-dire que la colonne ne doit contenir que des…"
---

Certaines colonnes listées dans un schéma de jeu de données peuvent être marquées comme uniques, c'est-à-dire que la colonne ne doit contenir que des valeurs uniques. Cela est géré via la propriété de colonne `is_unique`.

Remarque : les feuilles classées comme `raw_data_sheets` sont exemptées de cette règle.

**Implémentation** : `common_validators/unique_column_validator.py`

**Nom de la règle :** `UniqueColumnCheck`

#### Contrôle 1

Vérifie si des colonnes uniques attendues contiennent des valeurs non uniques dans les feuilles concernées.

Renvoie une `error` si des colonnes contiennent des valeurs non uniques.
