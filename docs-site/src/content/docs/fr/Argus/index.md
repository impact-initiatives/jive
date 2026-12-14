---
title: "À propos d'Argus"
description: "Argus est un framework Python conçu pour permettre l'examen et la validation de différents ensembles de données basés sur Excel. Cela s'effectue par la…"
---

Argus est un framework Python conçu pour permettre l'examen et la validation de différents ensembles de données basés sur Excel. 
Cela s'effectue par la construction d'un schéma d'ensemble de données et par la définition d'une liste de règles 
de validation qui doivent être exécutées sur les données.

Il fournit un pipeline de validation des données standardisé et rapide. 
Les ensembles de données sont automatiquement évalués par rapport aux normes organisationnelles minimales strictes (schémas) 
lors de leur téléversement, fournissant à l'utilisateur un retour immédiat sans aucune 
intervention manuelle.

##  Comment Argus sait quoi vérifier : schéma et règles de validation

Ce sont les deux blocs fondamentaux qui définissent ce qu'ARGUS vérifie et comment il le vérifie.

### Le schéma d'ensemble de données — le plan directeur

Le schéma est une description formelle de ce à quoi doit ressembler un ensemble de données valide. 
Il répond à la question : **que suis-je censé trouver ?**

Il définit :

- Quelles **feuilles** doivent être présentes, lesquelles sont facultatives et lesquelles doivent exister 
mais n'ont pas besoin d'être analysées
- Quelles **colonnes** sont requises dans chaque feuille
- Les **noms alternatifs** acceptés pour les feuilles et les colonnes 
(pour gérer les variations de nommage selon les pays ou les équipes)
- Si une colonne doit contenir des **valeurs uniques**
- Les valeurs spéciales utilisées par certaines vérifications — par exemple, 
quelles valeurs dans la colonne de consentement comptent comme « consentement donné »



### Les règles de validation — les vérifications

Chaque règle de validation est une vérification indépendante qui répond à une question précise sur les données. 
Par exemple :

- Toutes les feuilles requises sont-elles présentes ?
- Tous les enregistrements des données nettoyées ont-ils une entrée correspondante dans les données brutes ?
- Tous les changements du journal de nettoyage sont-ils reflétés dans les données nettoyées ?
- Les données contiennent-elles des informations personnelles potentielles (PII) ?

Les règles sont **modulaires** — chacune fait exactement une seule chose, et un ensemble de données peut utiliser n'importe quelle 
combinaison d'entre elles.

## Comment ils fonctionnent ensemble

Le schéma est la **référence partagée** sur laquelle la plupart des règles s'appuient. Une règle demande au schéma : 
*où dois-je regarder, et que dois-je y trouver ?* Puis elle vérifie les données réelles 
par rapport à cette attente.

Cette séparation est intentionnelle. Cela signifie que :

- Ajouter un nouvel ensemble de données nécessite seulement d'écrire un nouveau schéma — les règles existantes peuvent être réutilisées telles quelles
- Ajouter une nouvelle vérification nécessite seulement d'écrire une nouvelle règle — elle peut être appliquée immédiatement à n'importe quel 
type d'ensemble de données
- Les règles et les schémas peuvent évoluer indépendamment

## Détails techniques
Consultez le [readme du projet](https://github.com/impact-initiatives/jive/blob/main/common/argus/README.md) pour savoir comment construire, déployer et contribuer, ou les autres pages de la section `user-guide` pour un aperçu de plus haut niveau.