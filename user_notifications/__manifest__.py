{
    'name': 'User Notifications',
    'version': '19.0.1.0.0',
    'category': 'Discuss',
    'summary': "Personal 'My Notifications' list/kanban view and systray shortcut",
    'author': 'Stefan Wild',
    'license': 'LGPL-3',
    'depends': ['mail'],
    'data': [
        'views/mail_notification_views.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'user_notifications/static/src/scss/user_notifications.scss',
            'user_notifications/static/src/notification_systray/notification_systray_item.js',
            'user_notifications/static/src/notification_systray/notification_systray_item.xml',
        ],
    },
    'installable': True,
    'application': False,
    'auto_install': False,
}
