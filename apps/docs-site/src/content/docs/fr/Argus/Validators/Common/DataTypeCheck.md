---
title: "Contrôle du type de données"
description: "Les enquêtes Kobo peuvent spécifier un type de données pour les réponses (numérique, date, etc.). Les données du jeu de données doivent être du même type."
---

Les enquêtes Kobo peuvent spécifier un type de données pour les réponses (numérique, date, etc.). Les données du jeu de données doivent être du même type.

Remarque : ce contrôle traite actuellement les dates numériques Excel (ex. : 46187.0) comme invalides.

**Implémentation** : `common_validators/column_data_type_validator.py`

**Nom de la règle :** `DataTypeCheck`

#### Contrôle 1

Vérifie si les valeurs des questions de type numérique (`int`, `decimal`) sont toutes numériques.

Renvoie une `error` si des valeurs non numériques sont trouvées.

#### Contrôle 2

Vérifie si les valeurs des questions de type temporel (`date`) sont toutes temporelles.

Renvoie une `error` si des valeurs non temporelles sont trouvées.
