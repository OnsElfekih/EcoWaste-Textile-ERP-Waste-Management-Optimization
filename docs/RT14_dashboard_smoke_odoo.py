r"""Contrôle non destructif du dashboard dans un shell Odoo 17.

Dans le shell Odoo, après ouverture sur la base ERP :
exec(open(r'D:\ITBS\3BI\ERP\EcoWasteTextile\docs\RT14_dashboard_smoke_odoo.py',
          encoding='utf-8-sig').read())
"""
Scrap = env['stock.scrap']
values = Scrap.get_ecowaste_dashboard_data()

assert set(values) == {'kpis', 'materials', 'months', 'latest'}, values.keys()
kpi = values['kpis']
assert kpi['total'] == Scrap.search_count([]), 'Nombre total de rebuts incohérent'
closed = [('treatment_status', 'in', ['validated', 'completed'])]
for name in ('reuse', 'recycle', 'disposal'):
    expected = Scrap.search_count(closed + [('final_treatment', '=', name)])
    assert kpi[name] == expected, f'KPI {name} : {kpi[name]} != {expected}'
assert kpi['pending'] == Scrap.search_count([('treatment_status', '=', 'pending')]), 'KPI pending incorrect'
assert len(values['materials']) == 3, 'Trois catégories de matière attendues'
assert len(values['months']) == 6, 'Six mois attendus'
assert len(values['latest']) <= 3, 'Tableau limité à trois derniers rebuts'
reference_latest = Scrap.search([], order='create_date desc, id desc', limit=3)
assert [x['id'] for x in values['latest']] == reference_latest.ids, 'Ordre ou limite des derniers rebuts incorrect'

print('D03 : KPI cohérents avec la base Odoo')
print('D04 : 3 catégories matière, 6 mois présents')
print('D05 (données) : maximum 3 derniers rebuts, références et ordre cohérents')
print('KPI :', kpi)
print('Derniers rebuts :', [x['name'] for x in values['latest']])
print('Restent les essais manuels de liens, droits et défilement du navigateur.')
