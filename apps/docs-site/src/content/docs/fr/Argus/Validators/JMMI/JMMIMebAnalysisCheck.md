---
title: "Contrôles de l'analyse MEB JMMI"
description: "Les colonnes de l'analyse MEB JMMI obéissent à des standards de nommage. Ces contrôles valident les noms de colonnes de la feuille mebanalysis par…"
---

Les colonnes de l'analyse MEB JMMI obéissent à des [standards de nommage](https://acted.sharepoint.com/:x:/r/sites/IMPACT-Public_Services_Markets_Infrastructure/Shared%20Documents/Cash%20and%20Markets/Toolbox/Internal%20resources/1.%20Toolkits%20and%20guidance/JMMI/6.%20Data%20standardization%20guidelines/JMMI%20Minimum%20Data%20Standards/02_DICTIONARY_2024_JMMI_minimum_data_standards.xlsx?d=w3b0c300fc9c244c2b6bd0ed556f23e29&csf=1&web=1&e=UhA7Jv). Ces contrôles valident les noms de colonnes de la feuille `meb_analysis` par rapport à ces standards.

**Implémentation** : `jmmi/meb_analysis_validator.py`

**Nom de la règle :** `JMMIMebAnalysisCheck`

**Contrôle 1 (C001)**

Vérifie qu'il y a au moins deux colonnes se terminant par `"_local_currency"` et au moins deux colonnes se terminant par `"usd_xrate_official"`.

Renvoie une `error` si le nombre de colonnes est insuffisant.

**Contrôle 2 (C005)**

Vérifie que les variables numériques ne se terminent que par l'un des suffixes `"_currency"`, `"official"`, `"parallel"`, `"year"`.
Vérifie également s'il existe des variables non numériques portant ces suffixes.

Renvoie une `error` si des colonnes non conformes sont trouvées.
