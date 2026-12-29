---
title: "À propos d'Argus"
description: "Argus est un framework Python pour la révision et la validation de jeux de données basés sur Excel, selon des schémas définis et des règles de validation."
---

Argus est un framework Python destiné à la révision et à la validation de différents jeux de données basés sur Excel. Cela se fait en construisant un schéma de jeu de données et en spécifiant une liste de règles de validation à exécuter sur les données.

Il fournit un pipeline de validation de données standardisé et rapide. Les jeux de données sont automatiquement évalués par rapport aux normes minimales organisationnelles strictes (schémas) lors de leur importation, fournissant un retour à l'utilisateur sans aucune intervention manuelle.

##  Comment Argus sait quoi vérifier : schémas et règles de validation

Voici les deux éléments constitutifs qui définissent ce qu'Argus vérifie et comment il le vérifie.

### Le schéma du jeu de données — le plan directeur

Le schéma est une description formelle de ce à quoi un jeu de données valide doit ressembler. Il répond à la question : **qu'est-ce que je m'attends à trouver ?**

Il définit :

- quelles **feuilles** doivent être présentes, lesquelles sont facultatives, et lesquelles peuvent exister sans devoir être analysées ;
- quelles **colonnes** sont requises dans chaque feuille ;
- les **noms alternatifs** acceptés pour les feuilles et les colonnes (pour gérer les variations de nommage entre pays ou équipes) ;
- si une colonne doit contenir des **valeurs uniques** ;
- les valeurs spéciales utilisées par certaines vérifications — par exemple, quelles valeurs de la colonne de consentement comptent comme « consentement donné ».

### Les règles de validation — les vérifications

Chaque règle de validation est une vérification indépendante qui répond à une question précise sur les données. Par exemple :

- Toutes les feuilles requises sont-elles présentes ?
- Tous les enregistrements des données nettoyées ont-ils une entrée correspondante dans les données brutes ?
- Toutes les modifications du journal de nettoyage sont-elles reflétées dans les données nettoyées ?
- Les données contiennent-elles d'éventuelles informations personnelles (PII) ?

Les règles sont **modulaires** — chacune fait exactement une chose, et un jeu de données peut utiliser n'importe quelle combinaison d'entre elles.

## Comment elles fonctionnent ensemble

Le schéma est la **référence partagée** sur laquelle la plupart des règles s'appuient. Une règle demande au schéma : *où dois-je regarder, et qu'est-ce que je dois y trouver ?* Elle vérifie ensuite les données réelles par rapport à cette attente.

Cette séparation est intentionnelle. Elle signifie que :

- l'ajout d'un nouveau jeu de données ne nécessite que l'écriture d'un nouveau schéma — les règles existantes peuvent être réutilisées telles quelles ;
- l'ajout d'une nouvelle vérification ne nécessite que l'écriture d'une seule règle — celle-ci peut immédiatement être appliquée à tout type de jeu de données ;
- les règles et les schémas peuvent évoluer indépendamment.

## Contribution et déploiement
Pour les instructions de build, de déploiement et de contribution, consultez le [readme du projet](https://github.com/impact-initiatives/jive/blob/main/common/argus/), ou parcourez la section `Guides` pour un aperçu de plus haut niveau.
