---
title: "Contrôle des feuilles inattendues"
description: "Les feuilles inattendues sont des feuilles présentes dans un jeu de données mais ni associées ni trouvées dans le schéma du jeu de données."
---

Les feuilles inattendues sont des feuilles présentes dans un jeu de données mais ni associées ni trouvées dans le schéma du jeu de données.

**Implémentation** : `common_validators/unexpected_sheets_validator.py`

**Nom de la règle :** `UnexpectedSheetsCheck`

#### Contrôle 1

Vérifie si des feuilles inattendues sont présentes dans le jeu de données Excel.

Renvoie un `warning` si des feuilles sont trouvées.

#### Contrôle 2

Vérifie si des feuilles masquées sont présentes dans le jeu de données Excel.

Renvoie une `error` si des feuilles sont trouvées.
