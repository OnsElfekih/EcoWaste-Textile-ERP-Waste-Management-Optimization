# EcoWaste Textile — Prototype Machine Learning

## Objectif et portée

Le module `ecowaste_textile` utilise le Machine Learning pour proposer un traitement de valorisation d'un rebut textile. Il fonctionne **en parallèle** du moteur de règles métier. La décision finale et la justification sont saisies par un utilisateur dans Odoo 17.

**Nature des données :** le jeu de données et ses étiquettes sont synthétiques. Il ne représente pas des observations industrielles vérifiées. Les performances présentées sont celles de cette simulation uniquement.

## 1. Données

- Génération : `ml/generate_dataset.py`.
- Données : 3 000 lignes synthétiques, 7 caractéristiques d'entrée.
- Cible : `final_treatment` avec `reuse`, `recycle`, `disposal`.
- Découpage : 2 400 lignes d'entraînement et 600 lignes de test, stratifiées, `random_state=42`.
- Prétraitement : `OneHotEncoder(handle_unknown='ignore')` dans un `ColumnTransformer`.

Variables : `textile_material`, `waste_origin`, `waste_cause`, `textile_quality`, `scrap_size`, `textile_condition`, `hazard_level`.

Le fichier CSV généré peut ne pas être versionné. Recréer le dataset avec le même script et la même graine avant de reproduire une évaluation.

## 2. Entraînement, comparaison et sélection

`ml/train.py` entraîne les quatre candidats sur le même découpage :

| Modèle | Accuracy | F1-score macro |
| --- | ---: | ---: |
| Dummy Classifier (majoritaire) | 40,17 % | 19,10 % |
| Logistic Regression | **83,17 %** | **82,00 %** |
| Decision Tree | 82,33 % | 81,34 % |
| Random Forest | 82,33 % | 80,99 % |

Le script sélectionne le modèle non-Dummy avec le meilleur F1-score macro : **Logistic Regression**. Les résultats des quatre modèles sont stockés dans `ecowaste_textile/ml_artifacts/evaluation.json` ; seul le pipeline sélectionné est sauvegardé dans `ecowaste_textile/ml_artifacts/model.joblib`.

Pour Logistic Regression, les F1-scores par classe sont :

| Classe | F1-score | Rappel |
| --- | ---: | ---: |
| Réutilisation | 84,34 % | 83,82 % |
| Recyclage | 70,59 % | 67,92 % |
| Élimination | 91,08 % | 94,50 % |

Matrice de confusion, lignes = classes réelles, colonnes = prédictions :

| Réel \ Prédit | Réutilisation | Recyclage | Élimination |
| --- | ---: | ---: | ---: |
| Réutilisation | 202 | 31 | 8 |
| Recyclage | 33 | 108 | 18 |
| Élimination | 3 | 8 | 189 |

Résultat : **499 prédictions correctes sur 600**, soit **83,17 %** d'accuracy.

## 3. Calibration et seuil de confiance

Une analyse exploratoire du maximum de `predict_proba()` a été menée sur les 600 observations du jeu de test. La log loss obtenue est **0,417**.

| Seuil appliqué | Prédictions retenues | Couverture | Accuracy sur les retenues |
| --- | ---: | ---: | ---: |
| 60 % | 535 | 89,17 % | 86,36 % |
| 70 % | 487 | 81,17 % | 88,71 % |
| **80 %** | **381** | **63,50 %** | **93,18 %** |
| 90 % | 268 | 44,67 % | 98,13 % |

Le prototype conserve un **seuil expérimental fixe de 80 %**, codé dans `ml_prediction.py`, et non affiché comme champ modifiable dans le formulaire. Ce pourcentage est une probabilité prédite, pas une garantie de justesse. La calibration observée et l'accuracy parmi les prédictions retenues ne démontrent pas les performances de la politique complète d'arbitrage ML/règles.

**Limite méthodologique :** le jeu de test a servi au choix du modèle, puis à l'étude du seuil. Une sélection définitive nécessiterait un jeu de validation séparé et un jeu de test indépendant. Des combinaisons de caractéristiques peuvent être répétées dans les observations synthétiques.

## 4. Intégration Odoo

Fichier : `ecowaste_textile/models/ml_prediction.py`.

Le bouton **Prédire avec ML** n'est disponible que sur un rebut enregistré avec les sept caractéristiques, à l'état `draft` et `pending`. L'action :

1. charge un artefact `model.joblib` local et de confiance ;
2. vérifie les sept variables attendues ;
3. appelle `pipeline.predict()` et `pipeline.predict_proba()` ;
4. enregistre la classe, la confiance, la version `synthetic-v1` et la date ;
5. calcule accord/divergence et source de décision conseillée.

La prédiction est effacée si un utilisateur change les caractéristiques d'un rebut encore en attente. Une prédiction ne modifie jamais directement `final_treatment`.

### Priorité du mécanisme de décision

| Situation | Résultat |
| --- | --- |
| Risque élevé, mauvaise qualité ou textile sale | Élimination imposée par les règles |
| Recommandation métier `review` | Examen humain |
| ML absent | Règles métier |
| Règles et ML identiques | Accord |
| Divergence sans garde-fou avec confiance ≥ 80 % | ML conseillé |
| Divergence sans garde-fou avec confiance < 80 % | Règles métier conseillées |

Le choix final nécessite toujours une justification humaine. La validation de toute option contraire à un garde-fou est interdite.

## 5. Reproduction sur Windows

Depuis la racine du dépôt dans l'environnement Python d'entraînement :

```powershell
python -m pip install -r requirements-ml.txt
python ml/generate_dataset.py --rows 3000 --seed 42
python ml/train.py
python ml/predict.py
```

Le serveur Odoo peut utiliser un autre interpréteur Python : dans l'installation de développement, il s'agit de `D:\ITBS\3BI\ERP\Installation\python\python.exe`. Les dépendances nécessaires à la prédiction doivent être disponibles dans cet interpréteur. Après tout changement du code de module ou de l'artefact, redémarrer Odoo et mettre à niveau `ecowaste_textile` si nécessaire.

**Sécurité :** ne charger que des fichiers `.joblib` générés par des sources de confiance. Le chargement utilise le mécanisme pickle de Python.

## 6. Tests vérifiés

- RT07 : recherche de divergences entre garde-fous et prédictions ; 33 combinaisons relevées par le script exploratoire.
- RT08-A / RT08-B : garde-fou prioritaire et blocage d'une décision contraire.
- RT08-C : six scénarios exécutés directement dans le shell Odoo via `_compute_ml_decision_advice()` ; 6/6 réussis.
- RT09 : comparaison des quatre candidats, matrice de confusion, analyse de confiance et comparaison des seuils.
- RT10 : validation du workflow complet ; 7/7 scénarios réussis.
- RT12 : cas limites, prédiction invalidée après édition, absence de règle, recalcul ; 6/6 scénarios réussis.

Voir le bilan de validation dans `docs/RT14_preuves_et_tests.md`.

## 7. Perspectives

Recueillir des données industrielles vérifiées, créer des ensembles de validation/test indépendants, calibrer les probabilités, évaluer le taux de recours aux recommandations métier versus ML et mesurer les impacts réels de réutilisation/recyclage.
