---
title: "Contrôle des feuilles manquantes"
description: "Vérifie si des feuilles attendues sont absentes d'un jeu de données. Les feuilles attendues sont celles spécifiées dans le schéma du jeu de données,…"
---

Vérifie si des feuilles attendues sont absentes d'un jeu de données. Les feuilles attendues sont celles spécifiées dans le schéma du jeu de données, par exemple `clean_data`.

**Implémentation** : `common_validators/missing_sheets_validator.py`

**Nom de la règle :** `MissingSheetsCheck`

#### Contrôle 1

Vérifie si des feuilles listées comme obligatoires sont introuvables dans le jeu de données.

Renvoie une `error` si des feuilles sont manquantes.

#### Contrôle 2

Vérifie si des feuilles listées comme facultatives sont introuvables dans le jeu de données.

Renvoie un `warning` si des feuilles sont manquantes.
