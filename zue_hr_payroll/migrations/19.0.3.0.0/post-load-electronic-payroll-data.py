from odoo import SUPERUSER_ID, api
from odoo.addons.zue_hr_payroll import _load_electronic_payroll_data


def migrate(cr, version):
    _load_electronic_payroll_data(api.Environment(cr, SUPERUSER_ID, {}))
