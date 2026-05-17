{
    'name': 'Library Portal',
    'version': '1.0',
    'summary': 'Quản lý mượn sách qua Website Portal và API',
    'category': 'Website',
    'author': 'Your Name',
    'depends': ['website'],
    'data': [
        'security/ir.model.access.csv',
        'views/library_book_templates.xml',
    ],
    'installable': True,
    'application': True,
    'license': 'LGPL-3',
}