"""Idempotent patch for an existing EcoWaste Textile module. Run from repo root."""
from pathlib import Path
import re
import shutil
import sys

root = Path(__file__).resolve().parent
module = root / "ecowaste_textile"
files = {
    "manifest": module / "__manifest__.py",
    "init": module / "models" / "__init__.py",
    "menus": module / "views" / "recovery_rule_views.xml",
}
if not all(p.is_file() for p in files.values()):
    sys.exit("ERREUR : lancer depuis le dépôt EcoWaste Textile existant.")
backup = root.parent / "EcoWasteTextile_dashboard_backup"
backup.mkdir(exist_ok=True)
for path in files.values():
    dest = backup / path.name
    if not dest.exists():
        shutil.copy2(path, dest)

# Prepare all updates before writing anything.
manifest = files["manifest"].read_text(encoding="utf-8-sig")
if "'views/dashboard_views.xml'" not in manifest:
    marker = "'views/ml_prediction_views.xml',"
    if marker not in manifest:
        sys.exit("ERREUR : entrée de vue ML introuvable dans __manifest__.py")
    manifest = manifest.replace(marker, marker + "\n        'views/dashboard_views.xml',")
if "'ecowaste_textile/static/src/js/dashboard.js'" not in manifest:
    marker = "    'installable': True,"
    if marker not in manifest:
        sys.exit("ERREUR : marqueur installable introuvable dans __manifest__.py")
    manifest = manifest.replace(marker, """    'assets': {
        'web.assets_backend': [
            'ecowaste_textile/static/src/js/dashboard.js',
            'ecowaste_textile/static/src/xml/dashboard.xml',
            'ecowaste_textile/static/src/scss/dashboard.scss',
        ],
    },
""" + marker)
init = files["init"].read_text(encoding="utf-8-sig")
if "from . import dashboard" not in init:
    init = init.rstrip() + "\nfrom . import dashboard\n"
menus = files["menus"].read_text(encoding="utf-8-sig")
pattern = r'(<menuitem\s+id="menu_ecowaste_root"[\s\S]*?groups=")base\.group_system("\s*/>)'
if re.search(pattern, menus):
    menus = re.sub(pattern, r'\1stock.group_stock_user,base.group_system\2', menus, count=1)
elif 'id="menu_ecowaste_root"' not in menus:
    sys.exit("ERREUR : menu racine EcoWaste introuvable")
for path, content in [(files["manifest"], manifest), (files["init"], init), (files["menus"], menus)]:
    path.write_text(content, encoding="utf-8")
print("Tableau de bord intégré : manifest, imports Python, droits du menu.")
print("Copies de sauvegarde :", backup)
print("Redémarrer le service Odoo puis mettre à niveau ecowaste_textile.")
