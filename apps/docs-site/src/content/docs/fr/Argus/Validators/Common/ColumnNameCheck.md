---
title: "Contrôle des noms de colonnes"
description: "Lors de l'exportation des données depuis Kobo, les noms de colonnes doivent être des variables plutôt que des étiquettes."
---

Lors de l'exportation des données depuis Kobo, les noms de colonnes doivent être des variables plutôt que des étiquettes.

Remarque : les feuilles `survey` et `choices` de Kobo ne sont pas incluses dans ce contrôle.

**Implémentation** : `common_validators/column_name_validator.py`

**Nom de la règle :** `ColumnNameCheck`

#### Contrôle 1

Vérifie que les noms de colonnes sont des variables plutôt que des étiquettes. Cette vérification s'effectue par correspondance regex, afin de s'assurer que le nom de colonne ne contient que certains caractères.

Renvoie une `error` si des correspondances sont trouvées.
