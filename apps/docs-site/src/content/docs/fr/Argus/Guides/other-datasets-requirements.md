---
title: "Exigences pour les jeux de données « Autres »"
description: "Lorsque Argus ne dispose pas de schéma pour un programme particulier, il tente d'en construire un dynamiquement."
sidebar:
  order: 5
---

Lorsque `Argus` ne dispose pas d'un schéma pour un programme particulier, il tente d'en construire un dynamiquement. Pour que cela fonctionne, le jeu de données doit tout de même respecter un ensemble d'exigences concernant les noms des feuilles et des colonnes, ainsi que les feuilles et les colonnes requises.

Ceci est une extension des [Normes minimales de nettoyage des données quantitatives](https://acted.sharepoint.com/:x:/r/sites/IMPACT-Research/_layouts/15/doc2.aspx?sourcedoc=%7BE5FFC734-6939-46A0-8B13-B57357F83022%7D&file=Checklist-Template_Quant-Data%20Cleaning_Min%20Standards_v1.2_2026-03.xlsx&nav=MTVfezUzOENFNDQ1LTg5RDktNEQ1Ni04NjBFLUQ1Rjk5NkY1RUQyQX0&action=default&mobileredirect=true) et des [Normes minimales d'analyse des données quantitatives](https://acted.sharepoint.com/:x:/r/sites/IMPACT-Research/_layouts/15/Doc.aspx?sourcedoc=%7BD527AB3C-69BD-4D89-9F61-4CEEEC094EEC%7D&file=Checklist-Template_Quant-Data%20Analysis_Min%20Standards_v1.2_2026-03.xlsx&nav=MTVfe0IwOTI1RTE4LTNCMzktNDNDMS1BOThCLTRDNDM0MUQ0MzU2N30&action=default&mobileredirect=true). Elle liste des exigences supplémentaires pour les jeux de données afin de contribuer à garantir que ceux-ci peuvent correctement suivre toutes les étapes de validation requises dans `Argus`.

**REMARQUE** :
- Consultez les [fichiers de schéma](https://github.com/impact-initiatives/jive/tree/main/common/argus_schemas/other) pour obtenir les exigences actuelles concernant les feuilles de base.
- Le code qui implémente cela est [disponible ici](https://github.com/impact-initiatives/jive/blob/main/common/argus/src/argus/models/dynamic_schema.py), avec une explication du processus [disponible ici](/jive/en/argus/guides/dynamic-schema-generation/).

## Nettoyage des données quantitatives

Les autres jeux de données nécessitent la présence d'une liste de base de feuilles. Le jeu de données est analysé afin de classer les autres feuilles. Cela inclut de vérifier si des boucles sont présentes.

### À propos des boucles

#### Feuilles parentes

S'il existe des boucles, il est attendu qu'il y ait à la fois une feuille `raw_data` parente et une feuille `clean_data` parente. Les feuilles enfants doivent avoir une colonne qui se lie à la feuille parente.

#### Journaux de nettoyage

Il doit y avoir une feuille `cleaning_log` par feuille `clean_data`. Elle doit contenir une colonne Id qui se lie à la feuille `clean_data`.

#### Journaux de suppression

Il doit y avoir une feuille `deletion_log` par feuille `raw_data` si des suppressions ont été effectuées pour cette feuille `raw_data`. Elle doit contenir une colonne Id qui se lie à la feuille `raw_data`.

### Feuilles de base

Les noms de feuilles et de colonnes listés ci-dessous doivent correspondre exactement.

| **Nom de la feuille** | **Colonnes attendues** | **Notes** |
| --- | --- | --- |
| `survey` |   Toutes les colonnes d'enquête exportées depuis Kobo doivent être incluses  |  |
| `choices` |   Toutes les colonnes d'enquête exportées depuis Kobo doivent être incluses  |  |
| `read_me` |  |  |
| `checklist_data_cleaning` |  |  |
| `variable_tracker` | Colonnes de la liste de contrôle des normes minimales |  |
| `sampling_info` | Colonnes de la liste de contrôle des normes minimales | Obligatoire lorsque des pondérations sont ajoutées, sinon facultatif |
| `enumerator_performance_log` |  | Facultatif |


### Feuilles du jeu de données

Pour les feuilles du jeu de données, une certaine souplesse est permise dans leur nommage, mais chaque nom doit contenir certaines informations d'identification. Les exigences diffèrent légèrement en présence de relations parent-enfant issues de boucles.

#### Feuilles parentes ou absence de boucles

Lorsqu'il existe des feuilles parentes en raison de boucles, ou lorsqu'il n'y a pas de boucles, les feuilles et conventions de nommage suivantes sont requises.

Les noms spécifiques des feuilles sont flexibles tant que les exigences de nommage spécifiées sont respectées. Les noms ne tiennent pas compte de la casse et le texte requis peut se trouver n'importe où dans le nom. Pour améliorer la précision de la correspondance, les feuilles liées devraient avoir le même préfixe/suffixe (ou aucun préfixe/suffixe s'il n'y a pas de boucles). Par ex. :
- `clean_data`
- `raw_data`
- `cleaning_log`
- `deletion_log`

Les noms de colonnes d'ID des feuilles sont flexibles, mais le nom doit être cohérent d'une feuille à l'autre. Par exemple :
- `clean_data` possède une colonne Id unique et non nulle `uuid`
- `raw_data` possède une colonne Id unique et non nulle `uuid`
- `cleaning_log` possède une colonne Id non nulle `uuid` qui se lie à `clean_data`
- `deletion_log` possède une colonne Id unique et non nulle `uuid` qui se lie à `raw_data`

| **Type de feuille** | **Exigences de nommage** | **Colonnes attendues** | **Notes** |
| --- | --- | --- | --- |
| raw_data | Le nom de la feuille doit inclure `raw_data` |   • Une colonne ID unique. Ex. : uuid<br>• consent<br>• _id | • _id est une colonne générée par Kobo |
| clean_data | Le nom de la feuille doit inclure `clean_data` |   • Une colonne ID unique. Ex. : uuid<br>• _id | • Stratum n'est requis que pour une analyse pondérée, bien que cela ne soit pas vérifié actuellement.<br><br>• _id est une colonne générée par Kobo |
| cleaning_log | Le nom de la feuille doit inclure `cleaning_log` |   • Colonne ID de la feuille `clean_data` liée.<br>• `old_value`<br>• `new_value`<br>• `change_type`<br>• `variable` | • Les noms de colonnes ID doivent correspondre à ceux de la feuille `clean_data` liée. |
| deletion_log | Le nom de la feuille doit inclure `deletion_log` |   • Une colonne ID unique et non nulle. Ex. : uuid  <br>  • `reason_deletion` | • Les noms de colonnes ID doivent correspondre à ceux de la feuille `raw_data` liée. |
#### Feuilles enfants issues de boucles

Les noms spécifiques des feuilles sont flexibles tant que les exigences de nommage spécifiées sont respectées. Les noms ne tiennent pas compte de la casse et le texte requis peut se trouver n'importe où dans le nom. Pour améliorer la précision de la correspondance, les feuilles liées devraient avoir le même préfixe/suffixe (ou aucun préfixe/suffixe s'il n'y a pas de boucles). Par exemple :
- `hh_clean_data`
- `hh_raw_data`
- `hh_cleaning_log`
- `hh_deletion_log`

Les noms de colonnes d'ID des feuilles enfants sont flexibles, mais le nom doit être cohérent entre les feuilles liées. Par exemple :
- `edu_clean_data` possède une colonne Id unique et non nulle `edu_person_id` et un lien vers la feuille parente `hh_clean_data` via `uuid`.
- `edu_raw_data` possède une colonne Id unique et non nulle `edu_person_id` et un lien vers la feuille parente `hh_raw_data` via `uuid`.
- `edu_cleaning_log` possède une colonne Id non nulle `edu_person_id` qui se lie à `edu_clean_data`
- `edu_deletion_log` possède une colonne Id unique et non nulle `edu_person_id` qui se lie à `edu_raw_data`

| **Type de feuille** | **Exigences de nommage** | **Colonnes attendues** | **Notes** |
| --- | --- | --- | --- |
| raw_data | Le nom de la feuille doit inclure `raw_data` |   • Une colonne ID non nulle qui se lie à la feuille `raw_data` parente<br>• Une colonne id unique et non nulle | • Le nom de la colonne ID du parent doit correspondre à celui de la feuille `raw_data` parente. |
| clean_data | Le nom de la feuille doit inclure `clean_data` |   • Une colonne ID non nulle qui se lie à la feuille `clean_data` parente<br>  • Une colonne id unique et non nulle | • Le nom de la colonne ID du parent doit correspondre à celui de la feuille `raw_data` parente. <br> • _id est une colonne générée par Kobo |
| cleaning_log  | Le nom de la feuille doit inclure `cleaning_log` |   • Une colonne ID non nulle de la feuille `clean_data` liée<br>  • `old_value` <br>  • `new_value` <br>  • `change_type` <br>  • `variable` | • Le nom de la colonne ID doit correspondre à celui de la feuille `clean_data` liée. |
| deletion_log  | Le nom de la feuille doit inclure `deletion_log` |  • Une colonne ID unique et non nulle de la feuille `raw_data` liée <br>  • `reason_deletion` | • Le nom de la colonne ID doit correspondre à celui de la feuille `raw_data` liée. |

## Analyse des données quantitatives

### Feuilles de base

Les noms de feuilles et de colonnes listés ci-dessous doivent correspondre exactement.

| **Nom de la feuille** | **Colonnes attendues** | **Notes** |
| --- | --- | --- |
| `survey` |   Toutes les colonnes d'enquête exportées depuis Kobo doivent être incluses  |  |
| `choices` |   Toutes les colonnes d'enquête exportées depuis Kobo doivent être incluses  |  |
| `read_me` |  |  |
| `checklist_data_analysis` |  |  |
| `composite_indicators` | Colonnes de la liste de contrôle des normes minimales |  |

### Feuilles du jeu de données
| **Type de feuille** | **Exigences de nommage** | **Colonnes attendues** | **Notes** |
| --- | --- | --- | --- |
| `analysis_table` | Le nom doit inclure `analysis` |    | • Plusieurs tables `analysis` sont autorisées. |
