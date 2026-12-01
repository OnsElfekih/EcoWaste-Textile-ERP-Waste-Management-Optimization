"""Test en lecture seule a executer avec Odoo shell (variable env)."""

from odoo.exceptions import AccessError

USER_LOGIN = "ecowaste.test@gmail.com"
admin = env.ref("base.user_admin")
user = env["res.users"].search([("login", "=", USER_LOGIN)], limit=1)

assert admin.has_group("base.group_system"), "Administrateur sans groupe systeme"
assert user, f"Compte {USER_LOGIN} absent : ajuster USER_LOGIN"
assert not user.has_group("base.group_system"), "Utilisateur de test est administrateur !"
assert user.has_group("stock.group_stock_user"), "Donner les droits Inventaire a l'utilisateur"

for xmlid in (
    "ecowaste_textile.menu_ecowaste_root",
    "ecowaste_textile.menu_recovery_rules",
    "ecowaste_textile.menu_ecowaste_dashboard",
):
    menu = env.ref(xmlid)
    group_ids = set(menu.groups_id.ids)
    expected = env.ref("base.group_system").id
    assert group_ids == {expected}, (
        f"{xmlid}: groupes differents de base.group_system: {group_ids}"
    )
    print(f"OK menu admin : {xmlid}")

for label, operator in (("Administrateur", admin), ("Inventaire", user)):
    scrap = env["stock.scrap"].with_user(operator)
    print(f"{label}: read={scrap.check_access_rights('read', raise_exception=False)} "
          f"create={scrap.check_access_rights('create', raise_exception=False)} "
          f"write={scrap.check_access_rights('write', raise_exception=False)}")

assert env["stock.scrap"].with_user(user).check_access_rights(
    "read", raise_exception=False
), "L'utilisateur Inventaire ne peut pas lire les rebuts"
assert env["stock.scrap"].with_user(user).check_access_rights(
    "create", raise_exception=False
), "L'utilisateur Inventaire ne peut pas creer de rebuts"
assert env["stock.scrap"].with_user(user).check_access_rights(
    "write", raise_exception=False
), "L'utilisateur Inventaire ne peut pas modifier de rebuts"

admin_data = env["stock.scrap"].with_user(admin).get_ecowaste_dashboard_data()
assert "kpis" in admin_data, "Dashboard inaccessible pour l'administrateur"
print("OK ACT01 : administrateur accede aux donnees du dashboard")

try:
    env["stock.scrap"].with_user(user).get_ecowaste_dashboard_data()
except AccessError:
    print("OK ACT08 : dashboard refuse a l'utilisateur Inventaire")
else:
    raise AssertionError("FAIL : l'utilisateur Inventaire accede aux donnees")

rules = env["ecowaste.recovery.rule"].with_user(user)
assert not rules.check_access_rights("read", raise_exception=False)
assert not rules.check_access_rights("write", raise_exception=False)
assert not rules.check_access_rights("create", raise_exception=False)
assert not rules.check_access_rights("unlink", raise_exception=False)
print("OK ACT04 : configuration des regles interdite a l'utilisateur Inventaire")
print("Tous les controles automatiques en lecture seule ont reussi.")
