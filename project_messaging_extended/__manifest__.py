{
    'name': 'Project Messaging Extended',
    'version': '19.0.1.0.0',
    'category': 'Services/Project',
    'summary': 'Chatter toggle to show messages from all sub-tasks on a task',
    'author': 'Stefan Wild',
    'license': 'LGPL-3',
    'depends': ['project', 'mail'],
    'data': [],
    'assets': {
        'web.assets_backend': [
            'project_messaging_extended/static/src/core/thread_model_patch.js',
            'project_messaging_extended/static/src/chatter/chatter_patch.js',
            'project_messaging_extended/static/src/chatter/chatter.xml',
        ],
    },
    'installable': True,
    'application': False,
    'auto_install': False,
}
