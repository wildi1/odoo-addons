{
    'name': 'Project Tasks Recurring',
    'version': '19.0.1.0.0',
    'category': 'Services/Project',
    'summary': 'Create tasks automatically from recurring task templates',
    'author': 'Stefan Wild',
    'license': 'LGPL-3',
    'depends': ['project'],
    'data': [
        'security/ir.model.access.csv',
        'data/ir_cron.xml',
        'views/project_task_recurring_views.xml',
        'views/project_task_views.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}
