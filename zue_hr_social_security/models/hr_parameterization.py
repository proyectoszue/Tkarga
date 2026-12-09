from odoo import models, fields, api

#Tipos de Ausencia
class res_company(models.Model):
    _inherit = 'res.company'

    exonerated_law_1607 = fields.Boolean('Exonerado Ley 1607')
    z_pila_operator = fields.Selection([('asopagos', 'Asopagos'), ('miplanilla', 'MiPlanilla'), ('aportes_en_linea', 'Aportes en Línea'), ('soi', 'SOI')],
                                       string='Operador Pila', help='Con Asopagos, el plano deja en blanco el código ARL del detalle cuando coincide con el del encabezado.')
    entity_arp_id = fields.Many2one('hr.employee.entities',string='Entidad ARP')
    type_contributor = fields.Selection([('01', 'Empleador'),
                                            ('02', 'Independiente'),
                                            ('03', 'Entidades o universidades públicas con régimen especial en Salud'),
                                            ('04', 'Agremiación o Asociación'),
                                            ('05', 'Cooperativa o Precooperativa de trabajo asociado'),
                                            ('06', 'Misión Diplomática'),
                                            ('07', 'Organización administradora de programa de hogares de bienestar'),
                                            ('08', 'Pagador de aportes de los concejales, municipales o distritales'),
                                            ('09', 'Pagador de aportes contrato sindical'),
                                            ('10', 'Pagador programa de reincorporación'),
                                            ('11', 'Pagador aportes parafiscales del Magisterio'),
                                            ], string='Tipo de aportante')
    z_retirement_date_social_security = fields.Boolean(string='Tomar fecha de retiro para Seguridad Social')
