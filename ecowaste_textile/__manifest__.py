
{
    'name': 'EcoWaste Textile',
    'version': '17.0.1.0.0',
    'summary': 'Gestion écologique des déchets textiles',
    'category': 'Inventory',
    'author': 'EcoWaste Textile',
    'license': 'LGPL-3',
    'depends': ['stock', 'mrp'],
    'data': [
        'security/ir.model.access.csv',
        'views/stock_scrap_views.xml',
        'views/recovery_rule_views.xml',
        'views/ml_prediction_views.xml',
        'views/dashboard_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'ecowaste_textile/static/src/js/dashboard.js',
            'ecowaste_textile/static/src/xml/dashboard.xml',
            'ecowaste_textile/static/src/scss/dashboard.scss',
        ],
    },
    'installable': True,
    'application': False,
}
