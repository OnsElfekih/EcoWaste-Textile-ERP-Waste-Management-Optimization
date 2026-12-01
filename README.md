# EcoWaste Textile — ERP de gestion et de valorisation des déchets textiles

**Projet académique — Odoo 17 Community, Python, PostgreSQL, OWL, XML et SCSS**

## Présentation

EcoWaste Textile est un module personnalisé d'Odoo 17 qui étend le modèle de rebut d'inventaire `stock.scrap`. Il centralise la caractérisation des déchets textiles, propose des traitements de valorisation et conserve la trace de la décision humaine et de son exécution dans l'ERP.

Le prototype comprend :

- un moteur de règles métier configurables, avec priorités et garde-fous de sécurité ;
- un prototype Machine Learning entraîné sur des données **synthétiques** ;
- un mécanisme d'aide à la décision qui compare règles et ML ;
- un workflow de validation humaine et de clôture du traitement ;
- un **tableau de bord OWL** affichant les données de la base Odoo.

> Le modèle ML assiste l'utilisateur. Il ne choisit pas et n'exécute pas automatiquement le traitement final. Les résultats prédictifs ne sont pas validés sur des données industrielles réelles.

## Acteurs et accès

| Acteur fonctionnel | Utilisation | Contrôle dans le prototype |
| --- | --- | --- |
| Utilisateur Inventaire | Déclarer des rebuts, consulter le tableau de bord | Accès selon les groupes Inventaire et les règles d'accès Odoo |
| Responsable du traitement | Choisir, justifier et valider un traitement | Validation tracée avec utilisateur et date |
| Administrateur Odoo | Configurer les règles de valorisation | Modèle `ecowaste.recovery.rule` réservé au groupe administrateur `base.group_system` |

Ces rôles décrivent les responsabilités métier. Le module ne crée pas trois groupes de sécurité EcoWaste indépendants.

## Caractérisation des déchets

Pour chaque rebut, sept caractéristiques sont prises en charge :

| Champ Odoo | Valeurs |
| --- | --- |
| Matière textile | Coton, polyester, mélange |
| Origine | Découpe, couture, contrôle qualité |
| Cause | Chute de tissu, défaut de qualité, erreur de production |
| Qualité | Bonne, moyenne, mauvaise |
| Taille | Grande, moyenne, petite |
| État du textile | Propre, sale |
| Niveau de risque | Faible, moyen, élevé |

## Moteur de règles et sécurité

Les règles sont configurées dans **EcoWaste → Règles de valorisation** avec une priorité `sequence`. Le premier ensemble de critères correspondant est sélectionné ; un critère vide signifie « toute valeur ». En l'absence de règle correspondante, le système recommande une **évaluation nécessaire**.

Le garde-fou métier impose **Élimination** si au moins une condition est vraie : risque élevé, qualité mauvaise ou textile sale. Le traitement final contraire à ce garde-fou est refusé lors de la validation.

Lorsqu'une règle est créée, modifiée ou désactivée, le module recalcule les recommandations des rebuts encore en brouillon et en attente de traitement.

## Machine Learning et aide à la décision

Le pipeline `ml/train.py` compare Dummy Classifier, Logistic Regression, Decision Tree et Random Forest sur des observations synthétiques. Le meilleur F1-score macro, parmi les modèles non-Dummy, conduit à la sélection de **Logistic Regression** dans `ecowaste_textile/ml_artifacts/model.joblib`.

| Modèle | Accuracy | F1-score macro |
| --- | ---: | ---: |
| Dummy Classifier | 40,17 % | 19,10 % |
| Logistic Regression | **83,17 %** | **82,00 %** |
| Decision Tree | 82,33 % | 81,34 % |
| Random Forest | 82,33 % | 80,99 % |

Le seuil de confiance expérimental du prototype est fixé à **80 %**. L'ordre de décision est :

1. Garde-fou activé → règles métier, élimination obligatoire.
2. Règles demandant un examen ou aucune recommandation → examen humain.
3. ML indisponible → règles métier.
4. Règles et ML en accord → recommandation commune.
5. Divergence sans garde-fou et confiance ML ≥ 80 % → suggestion ML.
6. Divergence sous le seuil → suggestion des règles métier.

La décision finale reste humaine. L'utilisateur choisit `final_treatment` et renseigne sa justification.

La documentation de l'entraînement, des limites statistiques et de l'évaluation se trouve dans [README_ML.md](README_ML.md).

## Workflow de traitement

```text
Création d'un rebut (Inventaire / stock.scrap)
                 ↓
Caractérisation et recommandation métier
                 ↓
Prédiction ML explicite, si souhaitée
                 ↓
Suggestion et comparaison règles / ML
                 ↓
Traitement final choisi et justifié par l'utilisateur
                 ↓
Validation humaine : pending → validated
                 ↓
Validation du rebut dans Inventaire : state = done
                 ↓
Clôture du traitement EcoWaste : completed
```

L'application conserve le traitement final, le responsable, la date, la justification et le statut. Le traitement EcoWaste ne peut être clôturé que si la validation humaine et la sortie du stock ont été effectuées.

## Tableau de bord EcoWaste

Menu : **EcoWaste → Tableau de bord**.

La page est une action cliente Odoo utilisant OWL (`dashboard.js`, `dashboard.xml`), du SCSS et une méthode Python de consolidation des données (`models/dashboard.py`). Les données respectent les autorisations de consultation de l'utilisateur connecté.

| Élément | Source / règle de calcul |
| --- | --- |
| Total rebuts | Nombre de `stock.scrap` accessibles |
| Réutilisation | Traitement final `reuse` et statut `validated` ou `completed` |
| Recyclage | Traitement final `recycle` et statut `validated` ou `completed` |
| Élimination | Traitement final `disposal` et statut `validated` ou `completed` |
| À examiner | Statut `pending` |
| Répartition des traitements | Les quatre catégories précédentes, représentées en diagramme circulaire |
| Rebuts par matière | Décompte coton, polyester et mélange, pour les matières renseignées |
| Évolution mensuelle | Nombre de rebuts créés par mois, sur les six derniers mois |
| Derniers rebuts | **3** derniers enregistrements, avec lien vers la fiche et la liste complète |
| Aide ML | Rappel du modèle du prototype, de sa version et du seuil expérimental |

La page dispose d'un bouton **Actualiser** et d'un défilement vertical prévu pour afficher les sections situées en bas sans réduire le zoom du navigateur. Le nombre de trois lignes et le réglage de défilement correspondent aux adaptations locales de la branche `feature/ecowaste-dashboard` ; leur validation finale de présentation doit être effectuée dans Odoo.

**Interprétation des KPI :** les indicateurs par traitement portent sur les décisions déjà validées ou réalisées, tandis que « À examiner » compte les rebuts encore en attente. Le KPI « Total rebuts » porte sur tous les `stock.scrap` visibles, qu'ils soient ou non caractérisés. Les indicateurs ne sont pas des tonnages ni des gains environnementaux mesurés. Le tableau de bord ne calcule pas encore de comparaison avec une période précédente.

## Organisation du dépôt

```text
EcoWasteTextile/
├── ecowaste_textile/
│   ├── models/
│   │   ├── stock_scrap.py
│   │   ├── recovery_rule.py
│   │   ├── ml_prediction.py
│   │   └── dashboard.py
│   ├── views/
│   │   ├── stock_scrap_views.xml
│   │   ├── recovery_rule_views.xml
│   │   ├── ml_prediction_views.xml
│   │   └── dashboard_views.xml
│   ├── static/src/
│   │   ├── js/dashboard.js
│   │   ├── xml/dashboard.xml
│   │   └── scss/dashboard.scss
│   ├── security/ir.model.access.csv
│   └── ml_artifacts/{model.joblib,evaluation.json}
├── ml/{generate_dataset.py,train.py,predict.py}
├── tests_manual/
├── docs/
├── README_ML.md
└── requirements-ml.txt
```

## Installation et utilisation

Le module requiert une installation fonctionnelle d'Odoo 17 Community et PostgreSQL. Le manifest déclare les dépendances `stock` et `mrp`. Le dossier parent du module doit figurer dans `addons_path`.

Sur l'environnement de développement Windows utilisé pour ce projet :

- Serveur Odoo : `D:\ITBS\3BI\ERP\Installation\server\odoo-bin`.
- Configuration : `D:\ITBS\3BI\ERP\Installation\server\odoo.conf`.
- Python du serveur : `D:\ITBS\3BI\ERP\Installation\python\python.exe`.
- Base de travail : `ERP`.
- Dépôt : `D:\ITBS\3BI\ERP\EcoWasteTextile`.

Procédure : ajouter le dépôt dans `addons_path` si nécessaire, installer les bibliothèques ML dans le Python utilisé par Odoo, démarrer le service Odoo, puis installer ou **mettre à niveau** le module `ecowaste_textile` depuis Applications. Ne pas désinstaller la base existante.

Pour réentraîner le modèle synthétique avec l'environnement Python du projet :

```powershell
python -m pip install -r requirements-ml.txt
python ml/generate_dataset.py --rows 3000 --seed 42
python ml/train.py
python ml/predict.py
```

Les données synthétiques peuvent être régénérées ; `ml/data/textile_waste_synthetic.csv` n'est pas nécessairement conservé dans Git.

## Tests et validation

| Campagne | Résultat communiqué |
| --- | --- |
| RT08-C — aide à la décision dans le shell Odoo | **6/6** scénarios réussis |
| RT09 — évaluation synthétique | Accuracy 83,17 %, F1 macro 82,00 %, log loss 0,417 |
| RT10 — workflow Odoo complet | **7/7** scénarios réussis |
| RT11 — compilation / XML / état Git avant dashboard | Contrôles réussis |
| RT12 — tests des cas limites et recalcul des règles | **6/6** scénarios réussis |
| D01 — fichiers dashboard | Compilation Python et XML vérifiés |
| D02 — premier affichage dashboard | Affichage observé dans Odoo |
| D03–D07 — recette complète dashboard | À finaliser / documenter |

Voir [RT14 — bilan et preuves](docs/RT14_preuves_et_tests.md) pour le détail et les captures à produire. Un script de contrôle non destructif des KPI est disponible dans `docs/RT14_dashboard_smoke_odoo.py` et s’exécute dans le shell Odoo.

## Limites et perspectives

- Les étiquettes d'apprentissage sont générées par simulation : aucune généralisation industrielle n'est démontrée.
- Le jeu de test a aussi servi à sélectionner le modèle ; les mesures ne remplacent pas une validation indépendante.
- La calibration et le seuil de 80 % sont exploratoires. La performance de la décision combinée ML/règles n'a pas été estimée sur un jeu réel.
- Le tableau de bord visualise des comptages ERP, pas des poids récupérés, des économies ou un impact environnemental réellement mesuré.
- Perspectives : tests automatisés Odoo/CI, vraie collecte industrielle, calibration sur un jeu distinct, filtrage temporel du dashboard, KPI environnementaux et rôles métier dédiés.

## Livraison et démonstration

- [RT15 — complément pour le rapport ERP](docs/RT15_rapport_complement.tex)
- [RT16 — scénario de démonstration](docs/RT16_guide_demonstration.md)
- [RT16 — vérification avant livraison](docs/RT16_checklist_livraison.md)

**État : prototype fonctionnel et testé ; documentation, recette visuelle du dashboard et livraison en cours de finalisation.**
