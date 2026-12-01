# RT16 — Scénario de démonstration EcoWaste Textile

## Objectif

Démontrer un parcours de gestion des rebuts sous Odoo 17 Community, depuis l'identification du déchet jusqu'à la décision humaine, la validation du rebut et l'affichage des statistiques.

## Préparation

- Odoo 17 et PostgreSQL démarrés ; module `ecowaste_textile` mis à niveau.
- Le modèle local `synthetic-v1` est chargé et ses dépendances Python disponibles dans le serveur Odoo.
- Conserver quelques rebuts de démonstration existants ; ne pas modifier les données finalisées par inadvertance.
- Préparer un produit stockable utilisable pour les tests.
- Ouvrir **EcoWaste → Tableau de bord** au zoom navigateur 100 %.
- Afficher le dashboard à son état actuel, **pas** les valeurs fictives de la maquette.

## Démonstration guidée

### 1. Tableau de bord

Montrer les cinq KPI, le diagramme de répartition, les matières, l'évolution mensuelle sur six mois, puis **faire défiler** jusqu'au tableau des **3 derniers rebuts** et au panneau ML. Cliquer sur « Actualiser ». Expliquer que les décomptes proviennent des rebuts visibles dans Odoo et que les traitements sont comptés après validation.

### 2. Déclaration et caractérisation

Dans Inventaire → Rebuts → Nouveau, choisir un produit stockable (quantité 1) et renseigner :

| Champ | Valeur |
| --- | --- |
| Matière | Coton |
| Origine | Découpe |
| Cause | Chute de tissu |
| Qualité | Bonne |
| Taille | Grande |
| État | Propre |
| Risque | Faible |

Attendu : moteur de règles → **Réutilisation**.

### 3. Machine Learning et aide à la décision

Enregistrer le rebut puis cliquer **Prédire avec ML**. Attendu sur cette combinaison déjà testée : ML → Réutilisation ; accord règles/ML ; version `synthetic-v1`, avec confiance généralement voisine de 99,7 %. Montrer la source conseillée et rappeler que la prédiction ne valide pas le traitement.

### 4. Validation et traçabilité

Renseigner **Traitement final = Réutilisation** et une justification. Valider le traitement. Montrer le responsable et la date. Valider ensuite le rebut dans Inventaire puis marquer le traitement EcoWaste comme réalisé.

### 5. Garde-fou et cas de refus

Sur un autre rebut de démonstration, choisir Polyester / Découpe / Défaut de qualité / Mauvaise / Petite / Sale / Élevé. Attendu : **Élimination**. Tenter de choisir Recyclage, justifier et valider : le système doit refuser. Conserver le message d'erreur comme preuve de sécurité.

### 6. Règles configurables

Depuis un compte administrateur, afficher **EcoWaste → Règles de valorisation**. Expliquer la priorité (`sequence`), les critères laissés vides et le recalcul automatique pour les rebuts en attente. Utiliser une règle de démonstration, si nécessaire, puis la désactiver après le test.

### 7. Résultats ML et limites

Montrer les quatre algorithmes évalués et le choix de Logistic Regression : accuracy 83,17 %, F1 macro 82,00 % sur 600 lignes synthétiques. Au seuil de 80 %, la couverture observée est 63,50 % et l'accuracy parmi les prédictions retenues est 93,18 %.

Souligner la limite : **étiquettes et jeu de données synthétiques, aucune mesure réelle de l'efficacité industrielle**.

## Questions du professeur

**Pourquoi Odoo ?** Réutilisation du modèle `stock.scrap`, du workflow Inventaire et des mécanismes d'accès de l'ERP.

**Pourquoi deux moteurs ?** Les règles garantissent les contraintes explicites ; le ML propose une prédiction statistique complémentaire.

**Le ML valide-t-il un traitement ?** Non. Le responsable le choisit et le justifie ; le garde-fou peut interdire une option.

**Pourquoi 80 % ?** Compromis expérimental entre couverture et exactitude sur le jeu synthétique ; à recalibrer sur des données industrielles.

**Le dashboard est-il une maquette statique ?** Non. Il interroge `stock.scrap` et présente des indicateurs calculés selon les droits d'accès.

**Quelles perspectives ?** Validation sur données industrielles, seuil calibré, tests automatisés, droits spécialisés et KPI de masse/valorisation réelle.
