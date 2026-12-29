---
title: "Contrôle des colonnes obligatoires"
description: "Les colonnes attendues sont spécifiées dans le schéma du jeu de données. Par exemple, uuid dans cleandata. Les colonnes peuvent être soit obligatoires,…"
---

Les colonnes attendues sont spécifiées dans le schéma du jeu de données. Par exemple, `uuid` dans `clean_data`. Les colonnes peuvent être soit obligatoires, soit facultatives. Cela est géré via la propriété de colonne `required`.

**Implémentation** : `common_validators/mandatory_column_validator.py`

**Nom de la règle :** `MandatoryColumnsCheck`

#### Contrôle 1

Vérifie si des colonnes obligatoires listées dans le schéma du jeu de données sont introuvables.

Renvoie une `error` si des colonnes sont introuvables dans le jeu de données.

#### Contrôle 2

Vérifie si des colonnes facultatives listées dans le schéma du jeu de données sont introuvables.

Renvoie un `warning` si des colonnes sont introuvables.
