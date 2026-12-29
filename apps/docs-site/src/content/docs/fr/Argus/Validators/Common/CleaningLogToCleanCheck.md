---
title: "Contrôle du journal de nettoyage par rapport aux données nettoyées"
description: "Toutes les modifications listées dans un cleaninglog doivent être reflétées dans la feuille cleandata."
---

Toutes les modifications listées dans un `cleaning_log` doivent être reflétées dans la feuille `clean_data`.

Remarque :

- La précision des contrôles de valeurs `decimal` et `datetime` est réduite pour permettre des comparaisons plus flexibles.
- Tout enregistrement du `cleaning_log` ayant une valeur `uuid` de `'all'` est exclu de ce contrôle.
- Si un `cleaning_log` ne contient aucun enregistrement, le processus de validation est ignoré.

**Implémentation** : `common_validators/cleaning_log_to_clean_validator.py`

**Nom de la règle :** `CleaningLogToCleanCheck`

#### Contrôle 1

Vérifie si des réponses à l'enquête listées dans `cleaning_log` comportent plusieurs mises à jour pour la même question.

Renvoie un `warning` pour les enregistrements comportant plusieurs mises à jour. Ces enregistrements sont exclus des contrôles suivants.

#### Contrôle 2

Vérifie si des modifications listées dans `cleaning_log` ont la même valeur dans les colonnes `old_value` et `new_value`.

Renvoie un `warning` pour tout enregistrement dont l'ancienne et la nouvelle valeur sont identiques.

#### Contrôle 3

Vérifie si des questions listées dans `cleaning_log` sont absentes de la feuille `clean_data`.

Renvoie un `warning` pour toute question absente de `clean_data` et exclut ces questions des contrôles suivants.

#### Contrôle 4

Vérifie si des modifications listées dans le `cleaning_log` ne sont pas reflétées dans la feuille `clean_data`.

Renvoie une `error` pour toute modification du `cleaning_log` non reflétée dans `clean_data`.

#### Contrôle 5

Vérifie si aucune valeur n'a été enregistrée comme modification dans le `cleaning_log`. Cela repose sur les valeurs de la colonne `change_type`. Si aucune modification n'est trouvée, il est probable que des valeurs incorrectes soient utilisées dans cette colonne.

Renvoie une `error` si aucune modification n'est trouvée dans le `cleaning_log`.
