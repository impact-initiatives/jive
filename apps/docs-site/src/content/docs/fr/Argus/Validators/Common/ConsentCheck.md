---
title: "Contrôle du consentement"
description: "Toutes les réponses à l'enquête présentes dans le jeu de données doivent avoir donné leur consentement pour que leurs données soient collectées et…"
---

Toutes les réponses à l'enquête présentes dans le jeu de données doivent avoir donné leur consentement pour que leurs données soient collectées et utilisées.

**Implémentation** : `common_validators/consent_check_validator.py`

**Nom de la règle :** `ConsentCheck`

#### Contrôle 1

Vérifie qu'aucun enregistrement dans `raw_data` n'ayant pas donné de consentement n'est présent dans `clean_data`.

Renvoie une `error` si des enregistrements sont trouvés.
