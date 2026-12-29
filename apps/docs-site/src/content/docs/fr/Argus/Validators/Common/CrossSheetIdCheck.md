---
title: "Contrôle des identifiants entre feuilles"
description: "Ce contrôle vérifie si des valeurs d'identifiant sont trouvées dans des feuilles liables."
---

Ce contrôle vérifie si des valeurs d'identifiant sont trouvées dans des feuilles liables.

**Implémentation** : `common_validators/cross_sheet_id_check_validator.py`

**Nom de la règle :** `CrossSheetIdCheck`

#### Contrôle 1

Vérifie si les identifiants d'une feuille enfant ou traitée (`clean_data`, `cleaning_log`, etc.) sont absents d'une feuille parente ou de la feuille `raw_data` alors qu'ils devraient y figurer. Par exemple, les identifiants de `clean_data` doivent être dans `raw_data` ; les identifiants de `cleaning_log` doivent être dans `clean_data`.

Ce contrôle suppose que les identifiants doivent être trouvés.

Renvoie une `error` si des identifiants sont introuvables.

#### Contrôle 2

Vérifie si les identifiants d'une feuille enfant ou traitée (`deletion_log`) sont présents dans une autre feuille (`cleaning_log`) alors qu'ils ne devraient PAS s'y trouver. Par exemple, les identifiants de `deletion_log` ne doivent PAS être dans `cleaning_log`.

Note : si la feuille parente (`cleaning_log`, par exemple) est vide, le processus de validation est ignoré.

Ce contrôle suppose que les identifiants ne doivent pas être trouvés.

Renvoie une `error` si des identifiants sont trouvés.
