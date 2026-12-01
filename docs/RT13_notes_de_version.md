# RT13 — Notes de version de la branche dashboard

Branche : `feature/ecowaste-dashboard` (à publier depuis le poste Windows).

## Ajouts

- Nouvelle action cliente Odoo `ecowaste_textile.dashboard`.
- Nouveau menu EcoWaste → Tableau de bord.
- Méthode serveur `stock.scrap.get_ecowaste_dashboard_data()` utilisant les règles d'accès Odoo.
- Cinq KPI, diagramme circulaire, graphique par matière, évolution mensuelle des créations sur six mois.
- Tableau des derniers rebuts, réduit à **3 enregistrements** dans l'adaptation locale.
- Liens vers la liste complète et les fiches de rebuts.
- Panneau d'information sur le prototype ML, modèle Logistic Regression, version `synthetic-v1`, seuil expérimental de 80 %.
- Style SCSS et défilement vertical prévu pour voir le contenu sous les graphiques sans réduire le zoom.

## Conservation du comportement existant

- Modèle `stock.scrap` inchangé dans sa logique de traitement.
- Moteur de règles configurable, garde-fous métier et validation humaine conservés.
- La prédiction ML n'applique pas automatiquement le traitement final.

## Recette

Intégration D01 réussie ; premier rendu D02 observé. La vérification finale des KPI, des liens, des permissions, de la limitation à 3 et du défilement doit être documentée avant fusion dans `main`.
