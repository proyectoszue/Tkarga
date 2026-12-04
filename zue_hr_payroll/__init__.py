# -*- coding: utf-8 -*-

from . import controllers
from . import models

from odoo.tools.convert import convert_file

ELECTRONIC_PAYROLL_XML_CODES = ['NomElectronica_Carvajal', 'NomElectronica_FacturaTech', 'NomElectronica_Ajuste_Carvajal', 'NomElectronica_Ajuste_FacturaTech']
ELECTRONIC_PAYROLL_WS_NAMES = ['FacturaTech_ne_upload_xml', 'FacturaTech_ne_status_document', 'FacturaTech_ne_download_file_document', 'FacturaTech_ne_get_cune']


# Plantillas XML y servicios web de nómina electrónica: las bases que los recibieron de zue_electronic_invoice ya los tienen, solo se cargan si no existen.
def _load_electronic_payroll_data(env):
    env = env(context=dict(env.context, active_test=False))
    if not env['zue.xml.generator.header'].search_count([('code', 'in', ELECTRONIC_PAYROLL_XML_CODES)]):
        convert_file(env, 'zue_hr_payroll', 'data/zue_xml_generator_data_nom_elect.xml', {}, mode='init', noupdate=True)
    if not env['zue.request.ws'].search_count([('name', 'in', ELECTRONIC_PAYROLL_WS_NAMES)]):
        convert_file(env, 'zue_hr_payroll', 'data/zue_request_ws_ne_data.xml', {}, mode='init', noupdate=True)


def post_init_hook(env):
    _load_electronic_payroll_data(env)