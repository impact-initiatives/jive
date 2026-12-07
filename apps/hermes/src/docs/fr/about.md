# Jive, Argus et Hermes

Jive est un ensemble de composants visant à automatiser certaines étapes du processus de révision et de validation des jeux de données RQA. Deux de ces composants sont Argus et Hermes.

## Qu'est-ce que Hermes ?
Hermes est une application web frontend pour le framework de validation Argus. Elle permet aux utilisateurs d'exécuter facilement, de manière ponctuelle, les contrôles propres aux programmes et aux jeux de données intégrés dans Argus, avant de soumettre un jeu de données à un quelconque processus de révision formel.

## Qu'est-ce qu'Argus ?
Argus est conçu pour permettre la révision et la validation de différents jeux de données basés sur Excel. Cela s'effectue par la construction d'un schéma de jeu de données et par la spécification d'une liste de règles de validation devant être exécutées sur les données.

Il fournit un pipeline de validation des données standardisé et rapide.
Les jeux de données sont automatiquement évalués par rapport aux normes minimales organisationnelles strictes (schémas) dès leur téléversement, fournissant à l'utilisateur un retour immédiat sans aucune intervention manuelle.

### Comment Argus sait quoi contrôler : schéma et règles de validation

Voici les deux briques qui définissent ce qu'Argus contrôle et comment il le contrôle.

#### Le schéma de jeu de données — le plan directeur

Le schéma est une description formelle de ce à quoi doit ressembler un jeu de données valide.
Il répond à la question : **qu'est-ce que je m'attends à trouver ?**

Il définit :

- Quelles **feuilles** doivent être présentes, lesquelles sont facultatives et lesquelles peuvent exister sans nécessiter d'analyse
- Quelles **colonnes** sont requises dans chaque feuille
- Les **noms alternatifs** acceptés pour les feuilles et les colonnes
(pour gérer les variations de nommage selon les pays ou les équipes)
- Si une colonne doit contenir des **valeurs uniques**
- Les valeurs spéciales utilisées par certains contrôles — par exemple,
quelles valeurs de la colonne de consentement comptent comme « consentement donné »



#### Les règles de validation — les contrôles

Chaque règle de validation est un contrôle indépendant qui répond à une question précise sur les données. Par exemple :

- Toutes les feuilles requises sont-elles présentes ?
- Tous les enregistrements des données nettoyées ont-ils une entrée correspondante dans les données brutes ?
- Toutes les modifications du journal de nettoyage sont-elles reflétées dans les données nettoyées ?
- Les données contiennent-elles des informations personnelles potentielles (PII) ?

Les règles sont **modulaires** — chacune fait exactement une chose, et un jeu de données peut utiliser n'importe quelle combinaison d'entre elles.

### Comment ils fonctionnent ensemble

Le schéma est la **référence partagée** sur laquelle la plupart des règles s'appuient. Une règle demande au schéma : *où dois-je chercher, et qu'est-ce que je dois y trouver ?* Elle compare ensuite les données réelles à cette attente.

Cette séparation est volontaire. Elle signifie que :

- Ajouter un nouveau jeu de données nécessite uniquement l'écriture d'un nouveau schéma — les règles existantes peuvent être réutilisées telles quelles
- Ajouter un nouveau contrôle nécessite uniquement l'écriture d'une nouvelle règle — elle peut immédiatement être appliquée à n'importe quel type de jeu de données
- Les règles et les schémas peuvent évoluer indépendamment

## Argus et Hermes sont open source

Argus et Hermes sont open source et disponibles sur GitHub. Consultez le
[code d'Argus ici](https://github.com/impact-initiatives/jive/tree/main/common/argus)
et le [code d'Hermes ici](https://github.com/impact-initiatives/jive/tree/main/apps/hermes).

Les détails des schémas actuellement pris en charge sont
[disponibles ici](https://github.com/impact-initiatives/jive/tree/main/common/argus_schemas).

Les détails des règles de validation actuellement prises en charge sont
[disponibles ici](https://github.com/impact-initiatives/jive/tree/main/common/argus/src/docs/en/validators).

Plus de détails techniques sur le fonctionnement d'Argus sont disponibles dans la [documentation utilisateur](https://github.com/impact-initiatives/jive/tree/main/common/argus/src/docs/en/user-guide).