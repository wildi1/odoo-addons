{
    'name': 'Project Task Planned & Done Hours',
    'version': '19.0.1.0.0',
    'category': 'Services/Project',
    'summary': 'Planned hours, per-entry done hours and predicted end dates on tasks, '
               'milestones and projects, without timesheets',
    'author': 'Stefan Wild',
    'license': 'LGPL-3',
    'depends': ['project', 'web_timeline'],
    'data': [
        'security/ir.model.access.csv',
        'data/ir_cron.xml',
        'views/project_task_hours_wizard_views.xml',
        'views/project_task_type_views.xml',
        'views/project_task_views.xml',
        'views/project_project_views.xml',
        'views/project_milestone_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'project_task_hours/static/src/hours_stepper/hours_stepper_field.js',
            'project_task_hours/static/src/hours_stepper/hours_stepper_field.xml',
            'project_task_hours/static/src/hours_stepper/hours_stepper_field.scss',
            'project_task_hours/static/src/kanban_reload_on_move/kanban_reload_on_move.js',
        ],
    },
    'installable': True,
    'application': False,
    'auto_install': False,
}
