---
title: "Contrôles des noms de colonnes JMMI"
description: "Les colonnes JMMI obéissent à des standards de nommage. Ces contrôles valident les noms de colonnes de la feuille cleandata par rapport à ces…"
---

Les colonnes JMMI obéissent à des [standards de nommage](https://acted.sharepoint.com/:x:/r/sites/IMPACT-Public_Services_Markets_Infrastructure/Shared%20Documents/Cash%20and%20Markets/Toolbox/Internal%20resources/1.%20Toolkits%20and%20guidance/JMMI/6.%20Data%20standardization%20guidelines/JMMI%20Minimum%20Data%20Standards/02_DICTIONARY_2024_JMMI_minimum_data_standards.xlsx?d=w3b0c300fc9c244c2b6bd0ed556f23e29&csf=1&web=1&e=UhA7Jv). Ces contrôles valident les noms de colonnes de la feuille `clean_data` par rapport à ces standards. Bon nombre de ces règles font référence à des éléments de dictionnaire maintenus dans le [dépôt Argus Schemas](https://github.com/impact-initiatives/jive/tree/main/common/argus_schemas/jmmi/config).

**Implémentation** : `jmmi/column_name_validator.py`

**Nom de la règle :** `JMMIColumnNameCheck`

**Contrôle 1 (B001, B002)**

Vérifie que :

- les variables spécifiques au pays ont un préfixe approprié (`2B.d5_ISO_codes_prefix`)
- les variables spécifiques au pays ont un suffixe approprié (`2B.g2_variable_suffix`)

Renvoie une `error` si des colonnes non conformes sont trouvées.

**Contrôle 2 (B003)**

Vérifie si les variables spécifiques au pays ont des articles (`2B.d2_good_renaming`) et des noms de colonnes (`2B.d1_item_standard_column_name`) qui ont été standardisés.

Renvoie une `error` si des colonnes non conformes sont trouvées.

**Contrôle 3 (B004)**

Vérifie que les articles figurent dans le dictionnaire des articles (`2B.d2_good_renaming`).

Renvoie une `error` si des articles sont introuvables dans le dictionnaire.

#### Contrôle 4

Vérifie si les variables d'articles non spécifiques au pays ont des noms de colonnes absents du dictionnaire des noms de colonnes (`2B.d1_item_standard_column_name`).

Renvoie une `error` si des enregistrements sont introuvables dans le dictionnaire.

**Contrôle 5 (E001)**

Vérifie que certaines colonnes ont bien été supprimées.

Renvoie une `error` si des colonnes non conformes sont trouvées.
