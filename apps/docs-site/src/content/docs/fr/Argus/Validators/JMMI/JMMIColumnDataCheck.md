---
title: "Contrôles des données de colonnes JMMI"
description: "Certaines colonnes doivent contenir des données structurées d'une manière précise. Remarque : cette règle ne contrôle pas les valeurs vides — cela doit…"
---

Certaines colonnes doivent contenir des données structurées d'une manière précise. Remarque : cette règle ne contrôle pas les valeurs vides — cela doit être géré à l'aide de `EmptyColumnCheck`.

**Implémentation** : `jmmi/column_data_validator.py`

**Nom de la règle :** `JMMIColumnDataCheck`

**Contrôle 1 (D004)**

La colonne `country` des feuilles `clean_data`, `meb_analysis` et `mfs_analysis` ne doit contenir que 3 lettres majuscules.

Renvoie une `error` si des valeurs de colonnes non conformes sont trouvées.

**Contrôle 2 (D005)**

La colonne `round` de la feuille `clean_data` doit commencer par `country`, contenir `month` et se terminer par `year`.

Renvoie une `error` si des valeurs de colonnes non conformes sont trouvées.
