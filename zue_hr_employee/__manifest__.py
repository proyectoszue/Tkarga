# -*- coding: utf-8 -*-
{
    'name': "zue_hr_employee",

    'summary': """
        Módulo de nómina para la localización colombiana | Prametrización & Hoja de Vida Empleado & Contrato""",

    'description': """
        Módulo de nómina para la localización colombiana | Prametrización &  Hoja de Vida Empleado & Contrato      
    """,

    'author': "ZUE S.A.S",
    
    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/13.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Human Resources/Employees',
    'version': '19.0.3.2.0',
    'icon': '/zue_hr_employee/static/description/icon.png',

    # any module necessary for this one to work correctly
    'depends': ['base','hr','hr_skills','hr_payroll','hr_holidays','hr_payroll_account','l10n_latam_base','documents'],

    # always loaded
    'data': [
        # 'data/hr_tipos_cotizante_data.xml', VISTO COMENTADA POR ERROR EN MIGRACIÓN
        # 'data/hr_indicador_especial_pensiones_data.xml', VISTO COMENTADA POR ERROR EN MIGRACIÓN
        'data/ir_cron_data.xml',
        'security/ir.model.access.csv',        
        'views/actions_entities.xml',
        'views/actions_employee.xml',
        'views/actions_salary_attachment.xml',
        #'views/actions_partner_employee.xml',
        'views/actions_parametrization.xml',
        'views/actions_salary_rule.xml',
        'views/actions_contract.xml',
        'views/actions_labor_certificate_history.xml',
        'views/actions_labor_certificate_template.xml',
        'views/actions_parameterization_of_contributors.xml',
        'views/actions_hr_salary_history_report.xml',
        'views/actions_hr_skills.xml',
        'views/actions_employee_sanctions.xml',
        'views/actions_employee_report_curriculum.xml',
        'views/actions_retirement_severance_pay.xml',
        'views/actions_contact_employee_review.xml',
        'reports/report_certification.xml',         
        'reports/report_certification_template.xml',
        'reports/report_birthday_list.xml', 
        'reports/report_birthday_list_template.xml',
        'reports/report_personal_data_form_template.xml', 
        'reports/report_personal_data_form.xml',
        'reports/report_print_badge.xml',
        'reports/report_print_badge_template.xml',
        'reports/report_retirement_severance_pay.xml',
        'reports/report_retirement_severance_pay_template.xml',
        'views/menus.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'zue_hr_employee/static/src/js/badge_layout_editor.js',
            'zue_hr_employee/static/src/js/badge_layout_editor.xml',
            'zue_hr_employee/static/src/js/badge_layout_editor.scss',
        ],
    },
    'installable': True,
    'license': 'LGPL-3',
    'zue_functional': {
        'area': 'Talento humano y nómina',
        'summary': 'Módulo de nómina para la localización colombiana | Prametrización & Hoja de Vida Empleado & Contrato.',
        'features': [
            'Amplía la hoja de vida y contratación con tipos de empleado, entidades y devengos o deducciones.',
            'Gestiona cambios salariales y sanciones de empleados.',
            'Genera carnés y listados de cumpleaños.',
            'Revisa la consistencia entre contactos y empleados.',
            'Parametriza por año los porcentajes de salud según rangos de salarios mínimos.',
            'Carga al instalar los datos maestros de nómina (categorías, tipos de cotizante, parámetros anuales, entidades y riesgos).',
        ],
        'reports': [
            'Lista de Cumpleaños',
            'Certificacion laboral',
            'Formato Datos Personales',
            'Carta retiro de cesantías',
            'Generar informe configurable hoja de vida',
            'Informe configurable hoja de vida',
            'Historico de certificados laborales generados',
            'Configuración plantilla certificado laboral',
        ],
    },
}
