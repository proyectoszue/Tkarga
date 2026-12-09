# -*- coding: utf-8 -*-
{
    'name': "zue_hr_social_security",

    'summary': """
        Módulo de nómina para la localización colombiana | Seguridad Social""",

    'description': """
        Módulo de nómina para la localización colombiana | Seguridad Social
    """,

    'author': "ZUE S.A.S",
    
    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/13.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Human Resources/Payroll',
    'version': '19.0.1.3.0',
    'icon': '/zue_hr_social_security/static/description/icon.png',

    # any module necessary for this one to work correctly
    'depends': ['base','hr','hr_payroll','hr_holidays','zue_erp','zue_hr_employee','zue_hr_payroll','account','mail'],

    # always loaded
    'data': [
        'views/actions_parameterization.xml',
        'views/actions_hr_payroll_social_security.xml',
        'views/actions_hr_social_security_branches.xml',
        'views/actions_hr_provisions.xml',
        'views/actions_hr_consolidated_provisions.xml',
        'views/actions_hr_closing_configuration.xml',
        'views/actions_hr_entities_reports.xml',
        'views/actions_hr_report_expenses_employee.xml',
        'views/actions_vacation_book_reports.xml',
        'views/actions_hr_electronic_payroll.xml',
        'views/menus.xml',
        'reports/social_security_report_template.xml',
        'reports/social_security_report.xml',              
        'security/ir.model.access.csv',
    ],
    'license': 'LGPL-3',
    'zue_functional': {
        'area': 'Talento humano y nómina',
        'summary': 'Módulo de nómina para la localización colombiana | Seguridad Social.',
        'features': [
            'Liquida seguridad social y provisiones de nómina.',
            'Configura sucursales, centros de trabajo y contabilización del cierre mensual.',
            'Genera consolidados de provisiones y procesos de nómina electrónica relacionados.',
            'Muestra el detalle de cómo se calculó cada provisión en el modal de ejecución (activable en Ajustes).',
            'Permite elegir en Ajustes si la novedad de retiro usa la fecha de retiro o la de finalización del contrato.',
            'Permite parametrizar el operador PILA de la compañía y ajusta el código ARL del plano según el operador.',
        ],
        'reports': [
            'Informe seguridad social',
            'Reporte entidades',
            'Informe de costos por empleado',
            'Reporte libro de vacaciones',
        ],
    },
}
