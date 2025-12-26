{
    'name': 'ENSA Examen',
    'version': '1.0',
    'category': 'Education',
    'summary': 'Gestion des examens universitaires',
    'description': """
        Module de gestion des examens universitaires pour l'ENSA.
        Permet de planifier des examens, inscrire des étudiants et gérer les résultats.
    """,
    'author': 'Antigravity',
    'website': 'https://www.ensam.ma',
    'depends': ['base'],
    'data': [
        'security/ir.model.access.csv',
        'views/ensa_examen_views.xml',
    ],
    'demo': [],
    'installable': True,
    'application': True,
    'auto_install': False,
}
