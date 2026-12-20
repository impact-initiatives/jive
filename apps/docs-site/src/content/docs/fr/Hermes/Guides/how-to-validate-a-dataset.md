---
title: "Comment valider un jeu de données"
---
Ce guide explique comment importer un jeu de données pour validation et interpréter les résultats.

## Avant de commencer
### Le jeu de données
Votre fichier de jeu de données doit être un fichier Excel (.xlsx) contenant les feuilles et colonnes requises. Pour les jeux de données de programmes disposant de leur propre schéma, consultez leurs [exigences de programme](/jive/fr/resources/related-resources/). Pour les autres jeux de données, consultez [Exigences pour les autres jeux de données](/jive/en/argus/guides/other-datasets-requirements/).

### Règles de validation
Une liste consultable de toutes les règles de validation et de leurs sévérités est disponible sur la page `Règles de validation`. Elle est accessible dans le groupe `Validation` de la barre de navigation latérale `Hermes`. Elle est également disponible [ici](/jive/fr/argus/validators/).

## Étapes

1. Ouvrez la page `Valider un jeu de données`.
2. Sélectionnez la langue souhaitée dans la barre latérale. La page et l'ensemble des résultats seront affichés dans cette langue, si elle est disponible.
3. Sélectionnez un `Type de programme` parmi les options disponibles. Consultez [Exigences pour les autres jeux de données](/jive/en/argus/guides/other-datasets-requirements/) pour plus de détails sur les jeux de données `Other`.
4. Sélectionnez un `Type de sortie` parmi les options disponibles.
5. Sélectionnez `Upload` et choisissez votre Fichier du jeu de données (Excel).
6. Sélectionnez `Lancer la validation`. La validation s'exécute immédiatement et se termine généralement en moins d'une minute.
7. Consultez le résumé des résultats affiché sur la page.
8. Consultez le détail des résultats sur la page `Résultats de la validation` — accessible dans le volet de navigation latéral `Hermes` ou en sélectionnant `Voir les détails` dans l'une des sections du résumé.

Une fois que vous avez compris les problèmes, corrigez les lignes concernées dans votre jeu de données, importez le fichier corrigé et lancez à nouveau la validation.

## Comprendre le résumé des résultats
Le résumé des résultats contient plusieurs sections.

### Résultat de la validation
Une bannière indique si la validation a réussi (« VALIDATION RÉUSSIE ») ou échoué (« VALIDATION ÉCHOUÉE »). En cas d'échec, consultez les sections suivantes. En cas de succès, les sections suivantes ne sont pas affichées et aucune autre interaction avec `Hermes` n'est nécessaire.

### Problèmes critiques
Les problèmes critiques sont des échecs de validation qui empêchent l'exécution des processus de validation. Ils doivent être résolus et la validation relancée avant d'examiner tout autre problème.

:::danger[Problèmes critiques]
Corrigez tous les problèmes critiques et relancez la validation avant d'aborder toute autre section de cette page.
:::

Si des problèmes critiques sont détectés, ils apparaissent dans leur propre section, qui affiche :

- le nombre total de problèmes critiques détectés ;
- une ligne par problème, regroupés par règle de validation à l'origine du problème, indiquant le contenu concerné et la sévérité ;
- pour chaque problème :
    - **À propos de cette erreur** — sélectionnez pour afficher une explication de cette erreur spécifique ;
    - **Voir les détails** — ouvre la page `Résultats de la validation`, filtrée sur la règle de validation concernée.

Après avoir corrigé les lignes concernées dans votre jeu de données, importez le fichier corrigé et relancez la validation.

### Comptages des résultats de validation
Une bande en haut du résumé affiche le nombre de résultats pour chaque niveau de sévérité — `Admin Error`, `Error`, `Warning` et `Passed`. Utilisez-la pour évaluer d'un coup d'œil l'état général de votre jeu de données et déterminer le niveau de sévérité à traiter en premier. Chaque libellé comporte une fenêtre d'aide `?` qui explique la signification de la sévérité.

### Résumé des problèmes de validation
Les règles de validation qui renvoient des problèmes de sévérité `Warning` ou supérieure sont affichées dans un tableau. Chaque ligne représente une règle de validation et affiche :

- une case à cocher permettant de déplier une section de résumé pour la règle. La section de résumé est affichée sous le tableau ;
- la sévérité des problèmes détectés par la règle ;
- le nombre de vérifications échouées ;
- le nombre de problèmes individuels au sein de ces vérifications.

Par exemple, une règle ayant exécuté 5 vérifications dont 2 échouées et produisant 30 problèmes affiche « 2 vérifications échouées, 30 problèmes détectés ».

Sélectionnez une ligne pour déplier sa section de résumé, qui affiche :

- un résumé des résultats de la règle de validation ;
- les messages de validation renvoyés par la règle ;
- deux boutons :
    - **À propos de cette règle** — sélectionnez pour afficher une explication de cette règle de validation spécifique ;
    - **Voir les détails** — ouvre la page `Résultats de la validation`, filtrée sur cette règle de validation.

## Détails des résultats de validation
La page `Résultats de la validation` présente les résultats des vérifications individuelles qui constituent chaque règle de validation, afin que vous puissiez voir exactement quelles lignes de votre jeu de données sont concernées. Ouvrez-la en sélectionnant `Voir les détails` dans le résumé des résultats ou en la sélectionnant dans le volet de navigation latéral `Hermes`.

### Étapes
1. Sélectionnez les sévérités souhaitées. Par défaut, les sévérités `Warning` et supérieures sont sélectionnées, lorsqu'il y en a.
2. Sélectionnez les règles souhaitées ou laissez le champ vide pour afficher toutes les règles. Si vous avez ouvert la page via `Voir les détails`, la règle est présélectionnée.
3. Saisissez éventuellement une chaîne de recherche. La recherche porte sur les messages du validateur et leurs détails ; elle ne porte pas sur le contenu de votre jeu de données.

### Résultats
Chaque règle de validation correspondant à vos filtres apparaît sous forme de ligne indiquant le nom de la règle et la sévérité de ses problèmes, avec le nombre de problèmes détectés.

Sélectionnez une ligne pour la déplier et afficher le détail de chaque vérification effectuée par la règle. Pour chaque vérification, s'affichent :

- la sévérité du problème ;
- le message du problème ;
- un bouton **À propos de cette règle** — sélectionnez pour afficher une explication de cette règle de validation spécifique ;
- un tableau de détails. Celui-ci peut inclure les lignes concernées de votre jeu de données ou d'autres problèmes détectés par la vérification.

Si aucune ligne n'apparaît, effacez les filtres ou élargissez la sélection de sévérités — une liste vide peut signifier que les filtres masquent des résultats plutôt que que les données ont été validées avec succès.