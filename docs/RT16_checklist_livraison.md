# RT16 — Checklist de livraison et Git

## Avant le commit

- [ ] Vérifier `models/dashboard.py` : recherche des 3 derniers rebuts avec `limit=3`.
- [ ] Vérifier `static/src/scss/dashboard.scss` : défilement vertical possible à zoom 100 %.
- [ ] Redémarrer Odoo et mettre à niveau `ecowaste_textile` après les changements nécessaires.
- [ ] Tester les cinq KPI, les trois graphiques, le bouton Actualiser et les liens des derniers rebuts.
- [ ] Rejouer les contrôles Python / XML et vérifier les modifications `git diff --check`.
- [ ] Remplacer les captures intermédiaires par des captures du dashboard final (3 lignes visibles).
- [ ] Consulter `git diff` pour ne pas committer de secrets ni de fichiers temporaires (`.venv`, données locales, sauvegardes).
- [ ] Vérifier que la documentation décrit le comportement réellement observé.

## Commandes PowerShell — branche feature

```powershell
cd D:\ITBS\3BI\ERP\EcoWasteTextile

git branch --show-current
git status -sb
Select-String -Path .\ecowaste_textile\models\dashboard.py -Pattern 'limit\s*=\s*3'
Select-String -Path .\ecowaste_textile\static\src\scss\dashboard.scss -Pattern 'overflow-y'

python -m compileall -q .\ecowaste_textile\models
python -c "import pathlib, xml.etree.ElementTree as ET; files=list(pathlib.Path('ecowaste_textile').rglob('*.xml')); [ET.parse(p) for p in files]; print('XML valides :',len(files))"
git diff --check
```

**Premier commit : dashboard, sans écraser la branche `main`**

```powershell
git add ecowaste_textile install_dashboard.py
git diff --cached --stat
git commit -m "feat: add EcoWaste dashboard with scroll and three recent scraps"
git push -u origin feature/ecowaste-dashboard
```

**Deuxième commit : documentation RT13–RT16**

```powershell
git add README.md README_ML.md docs/
git diff --cached --stat
git commit -m "docs: update dashboard, ML validation and delivery guides"
git push origin feature/ecowaste-dashboard
```

**Vérification**

```powershell
git status -sb
git log -2 --oneline
git remote -v
```

On doit voir une branche propre et synchronisée avec `origin/feature/ecowaste-dashboard`.

## Après le push

- [ ] Ouvrir la branche `feature/ecowaste-dashboard` sur GitHub.
- [ ] Vérifier la présence des fichiers OWL/SCSS, des README et des documents RT14–RT16.
- [ ] Créer une pull request **feature/ecowaste-dashboard → main** et relire les changements.
- [ ] Ne fusionner qu'après la recette D03–D07 et la vérification de la documentation.
- [ ] Reporter le lien de la PR et la référence du commit dans le compte rendu du projet.

## Portée de la livraison

Le dépôt contient le code et les artefacts ML du prototype. La base de développement PostgreSQL et les rebuts de test ne sont pas inclus automatiquement dans Git. Un environnement réinstallé doit disposer d'Odoo 17, de PostgreSQL, du module et des dépendances nécessaires.
