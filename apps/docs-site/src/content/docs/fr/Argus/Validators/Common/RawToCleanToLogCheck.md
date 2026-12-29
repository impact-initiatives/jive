---
title: "Contrôle des données brutes, des données nettoyées et du journal de nettoyage"
description: "Toute modification effectuée entre les feuilles rawdata et cleandata doit être reflétée dans la feuille cleaninglog."
---

Toute modification effectuée entre les feuilles `raw_data` et `clean_data` doit être reflétée dans la feuille `cleaning_log`.

Remarques :

- La précision des contrôles de valeurs `decimal` et `datetime` est réduite pour permettre des comparaisons plus flexibles.
- Les questions/variables comparées dans ce contrôle n'incluent pas celles du `cleaning_log` ayant une valeur `uuid` de `'all'`.

**Implémentation** : `common_validators/raw_clean_cleaning_log_validator.py`

**Nom de la règle :** `RawToCleanToLogCheck`

#### Contrôle 1

Vérifie les différences entre les feuilles de données brutes et nettoyées, puis contrôle que toutes les différences sont reflétées dans le journal de nettoyage.

Renvoie une `error` si des différences ne sont pas reflétées dans le journal de nettoyage.

Renvoie une `error` s'il y a des différences et qu'aucun journal de nettoyage n'existe.
