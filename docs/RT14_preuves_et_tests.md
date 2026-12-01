# RT14 — Bilan des tests et registre des preuves

**Périmètre :** Odoo 17 Community — module `ecowaste_textile` — base de développement `ERP`.

## 1. Tests déjà exécutés

Les résultats ci-dessous reprennent les sorties terminal et les validations fournies au cours du projet. Ils ne constituent pas une nouvelle exécution indépendante.

| Référence | Scénarios | Résultat communiqué | Preuve disponible / complément |
| --- | --- | --- | --- |
| RT06 | Workflow de validation et réalisation | Réussi | Scénario SP/00007 observé précédemment ; capture finale à collecter |
| RT07 | Recherche exploratoire des divergences ML / garde-fou | 33 combinaisons signalées | Script `tests_manual/rt07_search.py` |
| RT08-A | Garde-fou prioritaire en cas de conflit | Réussi | Capture du formulaire à collecter |
| RT08-B | Refus du recyclage sous garde-fou | Réussi | Message Odoo vérifié ; capture à collecter |
| RT08-C | Six branches de l'aide à la décision dans le shell Odoo | **6/6** | Sortie terminal confirmée ; script `tests_manual/rt08c_odoo.py` |
| RT09 | Comparaison des algorithmes et seuils | Exécuté | `ml_artifacts/evaluation.json`, `tests_manual/rt09_threshold.py` |
| RT10 | Parcours de bout en bout et blocages | **7/7** | Réussite déclarée ; preuves Odoo à joindre |
| RT11 | Compilation Python, syntaxe XML, état Git | Réussi avant dashboard | Commandes terminal déjà exécutées |
| RT12 | Six cas limites et recalculs métier | **6/6** | Réussites déclarées ; captures à joindre |

### Cas RT08-C

| Condition testée | Attendu | Résultat |
| --- | --- | --- |
| Divergence sans garde-fou, confiance 92 % | Source ML | OK |
| Divergence sans garde-fou, confiance 65 % | Source règles | OK |
| Divergence sans garde-fou, confiance 80 % | Source ML | OK |
| Garde-fou actif, ML à 99 % | Élimination | OK |
| Accord règles / ML | Accord | OK |
| Recommandation `review` | Examen humain | OK |

Les six scénarios ont été testés sur des enregistrements virtuels Odoo (`new()`), avec appel direct à `_compute_ml_decision_advice()`. Ce test ne recrée pas une divergence naturelle du modèle sur la base métier et ne remplace pas le parcours utilisateur RT10.

### Cas RT10

| Référence | Vérification | Résultat déclaré |
| --- | --- | --- |
| RT10-A | Création et prédiction du rebut | OK |
| RT10-B | Traitement final et justification | OK |
| RT10-C | Validation du rebut d'inventaire | OK |
| RT10-D | Clôture du traitement EcoWaste | OK |
| RT10-E1 | Refus d'un traitement contraire au garde-fou | OK |
| RT10-E2 | Refus d'une clôture prématurée | OK |
| RT10-E3 | Élimination conforme puis clôture | OK |

### Cas RT12

| Référence | Vérification | Résultat déclaré |
| --- | --- | --- |
| RT12-A | Sept caractéristiques obligatoires pour le ML | OK |
| RT12-B | Changement d'une caractéristique → ancienne prédiction effacée | OK |
| RT12-C | Prédiction indisponible après validation | OK, également avec le compte de test |
| RT12-D | Validation refusée sans justification | OK |
| RT12-E | Aucune règle applicable → examen humain | OK |
| RT12-F | Ajout, modification et désactivation d'une règle → recalcul | OK |

## 2. Dashboard — constats et vérifications restantes

La première page du dashboard a été affichée dans Odoo le 1er décembre 2026. Les valeurs observées sur la capture initiale étaient :

| KPI / graphique | Valeur observée sur cette capture |
| --- | ---: |
| Total des rebuts | 16 |
| Réutilisation | 4 |
| Recyclage | 2 |
| Élimination | 3 |
| À examiner | 7 |
| Matière coton | 11 |
| Matière polyester | 4 |
| Matière mélange | 1 |
| Rebuts créés en novembre 2026 | 16 |

Il s'agit de valeurs observées à un instant donné, et non de nombres fixes du logiciel. La maquette initiale présentait des nombres illustratifs, différents des données Odoo.

| Test dashboard | Vérification | État |
| --- | --- | --- |
| D01 | Intégration des fichiers Python / OWL / XML / SCSS | Réalisé : compilation Python et 5 fichiers XML valides lors de l'intégration |
| D02 | Accès au menu et rendu des KPI / graphiques | Observé sur capture |
| D03 | Concordance des KPI avec `stock.scrap` | À contrôler sur la base courante |
| D04 | Donut, barres, courbe et données sur six mois | Rendu observé ; valeurs à valider |
| D05 | Navigation sur une des **3** dernières fiches et « Voir tous les rebuts » | À vérifier |
| D06 | Accès du compte stock et restriction des règles à l'administrateur | À vérifier |
| D07 | Molette et barre de défilement à 100 % de zoom, mise en page après limitation à 3 lignes | Modification locale annoncée ; essai final à documenter |

### Contrôle automatique complémentaire du dashboard

Un script de vérification non destructif est fourni : `docs/RT14_dashboard_smoke_odoo.py`. Il lit les KPI de la méthode Odoo, compare les résultats aux requêtes ORM et vérifie que la liste des derniers rebuts ne dépasse pas trois éléments. Il doit être exécuté dans le shell Odoo (sur la base `ERP`), **pas** avec le Python `.venv` seul. Son exécution effective reste à effectuer sur ton poste.

Dans le shell Odoo :

```python
exec(open(r"D:\ITBS\3BI\ERP\EcoWasteTextile\docs\RT14_dashboard_smoke_odoo.py", encoding="utf-8-sig").read())
```

## 3. Captures à produire pour le rapport et la démonstration

1. Dashboard complet à 100 % de zoom, avec les 5 KPI et les graphiques.
2. Partie basse du dashboard après défilement, montrant **3** derniers rebuts et l'aide ML.
3. Fiche rebut en accord règles / ML.
4. Fiche avec divergence et garde-fou prioritaire.
5. Message de blocage d'une décision interdite.
6. Formulaire de règle configurable et priorité.
7. Traitement validé, responsable, date et justification.
8. Rebut à l'état `done` et traitement à l'état `completed`.
9. Sortie console de RT08-C (6/6), tableau RT09 et sorties RT11/RT12 disponibles.

Déposer les captures dans `docs/preuves/`. Les deux captures déjà fournies du dashboard portent le suffixe `avant_ajustements` : elles précèdent la réduction de la table à trois enregistrements et la vérification du défilement vertical.

## 4. Relevé final à remplir dans Odoo

| Contrôle | Attendu | Résultat réel / capture |
| --- | --- | --- |
| Nombre de lignes « Derniers rebuts » | Maximum 3 | À renseigner |
| Défilement du tableau de bord | Fonctionne à zoom 100 % | À renseigner |
| Bouton Actualiser | Recharge les valeurs | À renseigner |
| Lien vers une fiche rebut | Ouvre la bonne référence | À renseigner |
| Droit accès du compte de test | Dashboard disponible si droit stock | À renseigner |
| Droits règles métier | Configuration administrateur uniquement | À renseigner |

## 5. Limites de la validation

- Les métriques ML proviennent de données synthétiques ; le jeu de test a été réutilisé pour choisir le modèle et analyser le seuil.
- Le dashboard présente des comptages d'objets `stock.scrap` et non des masses ou impacts environnementaux mesurés.
- Les comptes rendus manuels et captures doivent être archivés pour assurer une traçabilité complète des résultats.
