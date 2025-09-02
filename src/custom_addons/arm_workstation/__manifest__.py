{
    'name': "ARM Workstation",
    'summary': "Automated Workstation for Production Operators",
    'description': """
        ARM Module for Asai ERP/MES
        Allows operators to manage production tasks
    """,
    'author': "Your Name",
    'category': 'Operations',
    'version': '18.0.1.0.0',
    'depends': ['base'],
    'data': [
        'security/ir.model.access.csv',
        'views/arm_task_views.xml',
        'views/scrap_wizard_views.xml',
    ],
    'demo': [
        'demo/demo_data.xml',
    ],
    'application': True,
    'installable': True,
    'license': 'LGPL-3',
    'assets': {
        'web.assets_tests': [
            'arm_workstation/static/tests/**/*',
        ],
        'web.assets_backend': [
            'arm_workstation/static/css/task_cards.css',
        ],
    },
}