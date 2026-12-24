{
    'name': 'Equipment Inspection',
    'summary': 'Periodic equipment inspections with a result',
    'category': 'Supply Chain/Maintenance',
    'version': '20.0.1.0.0',
    'depends': ['maintenance'],
    'data': [
        'views/equipment_inspection_views.xml',
        'views/maintenance_equipment_views.xml',
        'security/ir.access.csv',
    ],
    'demo': ['demo/equipment_inspection_demo.xml'],
    'author': 'Metehan Uğuş',
    'license': 'LGPL-3',
}
