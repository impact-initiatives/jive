---
title: "Contrôle des valeurs NaN"
description: "Des valeurs numériques invalides comme -999 sont parfois saisies dans les enquêtes à la place d'une valeur légitime."
---

Des valeurs numériques invalides comme -999 sont parfois saisies dans les enquêtes à la place d'une valeur légitime.

Remarque : ce contrôle peut produire de faux positifs, car certaines valeurs incluses dans ce contrôle peuvent être des valeurs légitimes pour certaines questions. Vérifiez tout enregistrement signalé dans le cadre de ce contrôle.

**Implémentation** : `common_validators/nan_check_validator.py`

**Nom de la règle :** `NaNDataCheck`

#### Contrôle 1

Vérifie les données de toutes les feuilles chargées à la recherche de valeurs NaN. Les valeurs recherchées sont stockées dans `config.py`.

Renvoie une `error` si des valeurs sont trouvées.
