{
    'name': 'ERP Timesheets (Nhóm K)',
    'version': '19.0.1.0.0',
    'summary': 'Ghi và duyệt giờ công: đề tài Timesheets của Nhóm K',
    'category': 'Services/Timesheets',
    'author': 'Nhóm K',
    'license': 'LGPL-3',
    'depends': ['base', 'hr_timesheet', 'project'],
    'data': [
    'security/security.xml',
    'security/ir.model.access.csv',
    'views/period_views.xml',
],
    'demo': [
        'demo/demo_data.xml',
        'views/account_analytic_line_views.xml',
    ],
    'installable': True,
    'application': False,
}
