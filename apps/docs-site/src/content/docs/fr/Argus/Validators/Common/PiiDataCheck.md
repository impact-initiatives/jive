---
title: "Contrôle des données personnelles (PII)"
description: "Les données personnelles ne doivent pas être incluses dans un jeu de données publié/archivé. Ce contrôle examine toutes les feuilles à la recherche de…"
---

Les données personnelles ne doivent pas être incluses dans un jeu de données publié/archivé. Ce contrôle examine toutes les feuilles à la recherche de données personnelles potentielles.

**Implémentation** : `common_validators/pii_validator.py`

**Nom de la règle :** `PiiDataCheck`

#### Contrôle 1

Vérifie les noms de colonnes pour déterminer s'ils suggèrent la présence de données personnelles. `validators/options.py` contient une liste de noms de colonnes PII courants. Les noms de colonnes sont comparés à cette liste, avec en outre une correspondance approximative (fuzzy matching).

Renvoie un `warning` si des colonnes PII potentielles sont trouvées.

#### Contrôle 2

Vérifie les données des feuilles à la recherche de données personnelles potentielles à l'aide d'expressions regex. Cette vérification est actuellement limitée aux adresses e-mail et aux numéros de téléphone. Le contrôle des numéros de téléphone est assez basique/limité. Il recherche des nombres commençant par 0 ou +, qui ne sont pas des décimaux et qui comptent au moins 6 chiffres.

Renvoie un `warning` si des données personnelles potentielles sont trouvées.
