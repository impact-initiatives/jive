---
title: "Contrôle des valeurs vides dans les colonnes"
description: "Les colonnes du schéma du jeu de données possèdent une propriété allowemptyvalues qui détermine si une colonne peut contenir des valeurs vides."
---

Les colonnes du schéma du jeu de données possèdent une propriété `allow_empty_values` qui détermine si une colonne peut contenir des valeurs vides.

Remarque : les feuilles classées comme `raw_data_sheets` sont exemptées de cette règle.

**Implémentation** : `common_validators/empty_column_validator.py`

**Nom de la règle :** `EmptyColumnCheck`

#### Contrôle 1

Vérifie s'il y a des valeurs vides dans une colonne dont la propriété `allow_empty_values` est définie à False.

Renvoie une `error` si des valeurs vides sont trouvées.
