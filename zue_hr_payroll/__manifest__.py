# -*- coding: utf-8 -*-
{
    'name': "zue_hr_payroll",

    'summary': """
        Módulo de nómina para la localización colombiana | Liquidación de Nómina""",

    'description': """
        Módulo de nómina para la localización colombiana | Liquidación de Nómina
    """,

    'author': "ZUE S.A.S",
    
    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/13.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Human Resources/Payroll',
    'version': '19.0.3.0.2',
    'icon': '/zue_hr_payroll/static/description/icon.png',

    # any module necessary for this one to work correctly
    'depends': ['base','hr','resource','hr_payroll','hr_payroll_account','hr_holidays','hr_payroll_holidays','zue_erp','zue_hr_employee','zue_account','account','web','mail','documents_hr_payroll'],

    # always loaded
    'data': [
        # 'data/hr_type_tax_retention_data.xml', VISTO COMENTADA POR ERROR EN MIGRACIÓN
        'security/ir.model.access.csv',
        'views/res_config_settings_views.xml',
        'views/actions_loans.xml',        
        'views/actions_payslip.xml',
        'views/actions_payslip_calculation_detail.xml',
        'views/actions_leave.xml',     
        'views/actions_overtime.xml', 
        'views/actions_concepts_deduction_retention.xml',    
        'views/actions_calculation_rtefte_ordinary.xml', 
        'views/actions_payroll_flat_file.xml',
        'views/actions_payroll_flat_file_backup.xml',
        'views/actions_hr_payroll_posting.xml',
        'views/actions_payroll_report_zue.xml',
        'views/actions_payroll_vacation.xml',
        'views/actions_voucher_sending.xml',
        'views/actions_novelties_different_concepts.xml',
        'views/actions_hr_novelties_independents.xml',
        'views/actions_hr_accumulated_payroll.xml',
        'views/actions_hr_history_cesantias.xml',
        'views/actions_hr_history_prima.xml',
        'views/actions_hr_history_rtefte.xml',
        'views/actions_hr_report_leave_vs_work_entry.xml',
        'views/actions_hr_electronic_payroll.xml',
        'views/actions_hr_electronic_adjust_payroll.xml',
        'views/actions_hr_comparative_payroll_batch_report.xml',
        'views/actions_accumulated_reports.xml',
        'views/actions_hr_absence_history.xml',
        'views/actions_hr_consolidated_reports.xml',
        'views/actions_payslip_reports_template.xml',
        'views/actions_hr_transfers_of_entities.xml',
        'views/actions_hr_withholding_and_income_certificate.xml',
        'views/actions_payroll_detail_report.xml',
        'views/actions_hr_auditing_reports.xml',
        'views/actions_massive_generation_contracts.xml',
        'views/actions_employer_replacement.xml',
        'reports/reports_payslip_header_footer_template.xml',
        'reports/report_payslip.xml',
        'reports/report_payslip_vacations_templates.xml',
        'reports/report_payslip_contrato_templates.xml',
        'reports/reports_payslip_header_footer.xml',
        'reports/report_payslip_cesantias_prima_templates.xml',
        'reports/report_book_vacation.xml', 
        'reports/report_book_vacation_template.xml',      
        'reports/report_book_cesantias.xml', 
        'reports/report_book_cesantias_template.xml',
        'reports/hr_report_absenteeism_history.xml',
        'reports/hr_report_absenteeism_history_template.xml',
        'reports/hr_report_income_and_withholdings.xml',
        'reports/hr_report_income_and_withholdings_template.xml',
        'reports/report_payroll_zue.xml',
        'views/actions_account_journal.xml',
        'views/actions_res_partner.xml',
        'views/actions_hr_absenteeism_history.xml',
        'views/actions_work_income_and_pensions.xml',
        'views/menus.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'zue_hr_payroll/static/src/**/*',
        ],
    },
    'post_init_hook': 'post_init_hook',
    'license': 'LGPL-3',
    'zue_functional': {
        'area': 'Talento humano y nómina',
        'summary': 'Módulo de nómina para la localización colombiana | Liquidación de Nómina.',
        'features': [
            'Calcula nómina colombiana, acumulados y retención en la fuente, conservando el tipo de contrato colombiano en el detalle.',
            'Configura reglas de deducción tributaria, tipos de impuesto y sustitución patronal.',
            'Conserva el histórico de ausencias y los motivos de retiro registrados como texto en las liquidaciones.',
            'Genera nómina electrónica y notas de ajuste, e incluye sus plantillas XML y servicios web sin depender de la facturación electrónica.',
            'Permite filtrar resultados de nómina electrónica y notas de ajuste por estado: todos, aceptados o fallidos.',
            'Restringir eliminación de registros en la grilla de nómina electrónica cuando el proceso se encuentre en estado finalizado',
            'Valida que la cuenta bancaria principal tenga banco y código BIC antes de generar el plano de nómina.',
        ],
        'reports': [
            'Historico de Ausentismos',
            'Certificado ingreso y retenciones',
            'Comprobante de Nómina',
            'Libro de Cesantías',
            'Libro de Vacaciones',
            'Informe de Liquidación',
            'Reporte acumulados',
            'Reporte Auditoria',
            'Informe Comparativo de Liquidaciones',
            'Reporte Consolidados',
        ],
    },
}

