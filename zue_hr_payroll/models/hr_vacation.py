# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError
from .browsable_object import BrowsableObject, InputLine, WorkedDays, Payslips
from odoo.tools import float_compare, float_is_zero

from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta
import math

class hr_vacation(models.Model):
    _name = 'hr.vacation'
    _description = 'Historico de vacaciones'
    
    employee_id = fields.Many2one('hr.employee', 'Empleado')
    employee_identification = fields.Char('Identificación empleado')
    initial_accrual_date = fields.Date('Fecha inicial de causación')
    final_accrual_date = fields.Date('Fecha final de causación')
    departure_date = fields.Date('Fechas salida')
    return_date = fields.Date('Fecha regreso')
    base_value = fields.Float('Base vacaciones disfrutadas')
    base_value_money = fields.Float('Base vacaciones remuneradas')
    business_units = fields.Integer('Unidades hábiles')
    value_business_days = fields.Float('Valor días hábiles')
    holiday_units = fields.Integer('Unidades festivos')
    holiday_value = fields.Float('Valor días festivos')
    units_of_money = fields.Integer('Unidades dinero')
    money_value = fields.Float('Valor en dinero')
    total = fields.Float('Total')
    payslip = fields.Many2one('hr.payslip', 'Liquidación')
    leave_id = fields.Many2one('hr.leave', 'Ausencia')
    version_id = fields.Many2one('hr.version', 'Contrato')
    rel_contract_date_start = fields.Date(string='Rel fecha de inicio', store=True)

    @api.depends('employee_id', 'departure_date', 'return_date')
    def _compute_display_name(self):
        for record in self:
            record.display_name = "Vacaciones {} del {} al {}".format(record.employee_id.name, str(record.departure_date),str(record.return_date))

    @api.model_create_multi
    def create(self, values_list):
        for vals in values_list:
            if vals.get('employee_identification'):
                obj_employee = self.env['hr.employee'].search([('identification_id', '=', vals.get('employee_identification'))], limit=1)
                vals['employee_id'] = obj_employee.id
            if vals.get('employee_id'):
                obj_employee = self.env['hr.employee'].search([('id', '=', vals.get('employee_id'))], limit=1)
                vals['employee_identification'] = obj_employee.identification_id
        
        res = super(hr_vacation, self).create(values_list)
        return res

class hr_vacation_period_caused(models.Model):
    _name = 'hr.vacation.period.caused'
    _description = 'Vacaciones con la base del periodo causado en liquidación de contrato'

    z_slip_id = fields.Many2one('hr.payslip', string='Liq de contrato', required=True, ondelete="cascade")
    z_date_start = fields.Date(string='Fecha Inicio', required=True)
    z_date_end = fields.Date(string='Fecha Fin', required=True)
    z_wage = fields.Float(string='Salario')
    z_daily_wage = fields.Float(string='Salario Diario')
    z_variable = fields.Float(string='Variable')
    z_daily_variable = fields.Float(string='Variable diario')
    z_base = fields.Float(string='Base')
    z_amount = fields.Float(string='Monto a pagar')


class hr_payslip_paid_vacation(models.Model):
    _name = 'hr.payslip.paid.vacation'
    _description = 'Liquidación vacaciones remuneradas'

    slip_id = fields.Many2one('hr.payslip',string='Nómina', required=True)
    paid_vacation_days = fields.Integer(string='Cantidad de días', required=True)
    start_date_paid_vacation = fields.Date(string='Fecha inicial', required=True)
    end_date_paid_vacation = fields.Date(string='Fecha final', required=True)

    @api.onchange('paid_vacation_days','start_date_paid_vacation')
    def _onchange_paid_vacation_days(self):
        for record in self:
            if record.paid_vacation_days > 0 and record.start_date_paid_vacation:
                date_to = record.start_date_paid_vacation - timedelta(days=1)
                cant_days = record.paid_vacation_days
                days = 0
                days_31 = 0
                while cant_days > 0:
                    date_add = date_to + timedelta(days=1)
                    cant_days = cant_days - 1
                    days += 1
                    days_31 += 1 if date_add.day == 31 else 0
                    date_to = date_add

                record.end_date_paid_vacation = date_to
                record.paid_vacation_days = days - days_31

class Hr_payslip_line(models.Model):
    _inherit = 'hr.payslip.line'

    initial_accrual_date = fields.Date('C. Inicio')
    final_accrual_date = fields.Date('C. Fin')
    vacation_departure_date = fields.Date('Fechas salida vacaciones')
    vacation_return_date = fields.Date('Fechas regreso vacaciones')
    vacation_leave_id = fields.Many2one('hr.leave', 'Ausencia')
    business_units = fields.Integer('Unidades hábiles')
    business_31_units = fields.Integer('Unidades hábiles - Días 31')
    holiday_units = fields.Integer('Unidades festivos')
    holiday_31_units = fields.Integer('Unidades festivos  - Días 31')

class Hr_payslip(models.Model):
    _inherit = 'hr.payslip'

    paid_vacation_ids = fields.One2many('hr.payslip.paid.vacation', 'slip_id', string='Vacaciones remuneradas')
    refund_date = fields.Date(string='Fecha reintegro')
    z_vacation_period_caused_ids = fields.One2many('hr.vacation.period.caused', 'z_slip_id', string='Vacaciones con la base del periodo causado en liquidación de contrato')
    z_vacation_contract_line_skip = fields.Boolean(string='Línea vacaciones contrato omitida por histórico', default=False, copy=False)

    def unlink(self):
        for record in self:
            if record.state not in ('draft', 'cancel'):
                raise UserError("Solo se pueden eliminar recibos en estado 'Borrador' o 'Cancelado'.")
            if record.z_vacation_period_caused_ids:
                record.z_vacation_period_caused_ids.sudo().unlink()
        return super(Hr_payslip, self).unlink()

    def _add_days_360(self, start_date, days_360_to_add):
        """
        Suma días en convención 30/360 (cada mes tiene 30 días, día 31 se trata como 30).
        Asegura que el cálculo de causación de vacaciones se base en 360 días.
        """
        if not start_date or days_360_to_add <= 0:
            return start_date
        y, m, d = start_date.year, start_date.month, min(start_date.day, 30)
        total = (y * 360) + ((m - 1) * 30) + (d - 1) + days_360_to_add
        new_y, rem = total // 360, total % 360
        new_m, new_d = (rem // 30) + 1, (rem % 30) + 1
        try:
            return datetime(new_y, new_m, new_d).date()
        except ValueError:
            new_d = min(new_d, 28 if new_m == 2 else (30 if new_m in [4, 6, 9, 11] else 31))
            return datetime(new_y, new_m, new_d).date()

    def computeFinalAccrualDate360(self, initial_accrual_date, days_360_to_add):
        """
        Fecha final de causación alineada con dias360 (periodo inclusivo entre fechas).
        Ajusta hacia atrás hasta evitar días adicionales frente al objetivo 30/360.
        """
        if not initial_accrual_date or days_360_to_add <= 0:
            return initial_accrual_date
        days_360_to_add = int(days_360_to_add)
        # El día inicial cuenta dentro del periodo
        final_accrual_date = self._add_days_360(initial_accrual_date, days_360_to_add - 1)
        if self.dias360(initial_accrual_date, final_accrual_date) > 360:
            final_accrual_date = final_accrual_date - timedelta(days=(self.dias360(initial_accrual_date, final_accrual_date) - 360))
        return final_accrual_date

    #--------------------------------------------------LIQUIDACIÓN DE VACACIONES---------------------------------------------------------#

    def _get_payslip_lines_vacation(self,inherit_contrato=0,localdict=None,inherit_nomina=0):
        def _sum_salary_rule_category(localdict, category, amount):
            if category.parent_id:
                localdict = _sum_salary_rule_category(localdict, category.parent_id, amount)
            localdict['categories'].dict[category.code] = localdict['categories'].dict.get(category.code, 0) + amount
            return localdict

        def _sum_salary_rule(localdict, rule, amount):
            localdict['rules_computed'].dict[rule.code] = localdict['rules_computed'].dict.get(rule.code, 0) + amount
            return localdict

        self.ensure_one()
        if inherit_contrato != 0:
            self.z_vacation_contract_line_skip = False
        result = {}
        result_not = {}
        rules_dict = {}
        worked_days_dict = {line.code: line for line in self.worked_days_line_ids if line.code}
        inputs_dict = {line.code: line for line in self.input_line_ids if line.code}
        pay_vacations_in_payroll = bool(self.env['ir.config_parameter'].sudo().get_param('zue_hr_payroll.pay_vacations_in_payroll')) or False
        round_payroll = bool(self.env['ir.config_parameter'].sudo().get_param('zue_hr_payroll.round_payroll')) or False

        employee = self.employee_id
        version = self.version_id
        year = self.date_from.year
        annual_parameters = self.env['hr.annual.parameters'].search([('year', '=', year)])

        #Se obtienen las entradas de trabajo
        date_from = datetime.combine(self.date_from, datetime.min.time())
        date_to = datetime.combine(self.date_to, datetime.max.time())
        work_entries = self.env['hr.work.entry'].search([
            ('state', 'in', ['validated', 'draft']),
            ('date', '>=', date_from),
            ('date', '<=', date_to),
            ('version_id', '=', version.id),
            ('leave_id', '!=', False)
        ])

        initial_accrual_date = False
        final_accrual_date = False
        leave_holidays = 0
        leave_business_days = 0
        leave_number_of_days = 0
        leaves_time = []
        leaves_money = []
        leaves = {}
        leave_time_ids = []
        for leave in work_entries.sorted(key=lambda w:w.date):
            leaves = {}
            if leave.leave_id.holiday_status_id.is_vacation and leave.leave_id.id not in leave_time_ids:
                leave_holidays = leave.leave_id.holidays
                leave_business_days = leave.leave_id.business_days
                leave_number_of_days = leave.leave_id.number_of_days

                leaves['IDLEAVE'] = leave.leave_id.id
                # En liquidación de vacaciones la cantidad incluye el día 31.
                leaves[leave.work_entry_type_id.code] = ((leave_business_days or 0) + (leave_holidays or 0) + (leave.leave_id.days_31_business or 0) + (leave.leave_id.days_31_holidays or 0))
                leaves['HOLIDAYS'+leave.work_entry_type_id.code] = leave_holidays
                leaves['BUSINESS'+leave.work_entry_type_id.code] = leave_business_days

                #Días pertenecientes a la liquidación de nómina
                if inherit_nomina != 0:
                    # Obtener si el dia sabado es habil | Guardar dias fines de semana 5=Sabado & 6=Domingo
                    lst_days = [5, 6] if employee.sabado == False else [6]
                    #Obtener fechas
                    initial_date = leave.leave_id.request_date_from if leave.leave_id.request_date_from >= self.date_from else self.date_from
                    # Si la nómina termina el 30 de un mes de 31 días, el día 31 se cuenta (no se paga, pero causa)
                    count_day_31 = self.company_id.z_vacation_day_31_in_payroll and (self.date_to + timedelta(days=1)).day == 31
                    payslip_end_date = self.date_to + timedelta(days=1) if count_day_31 else self.date_to
                    end_date = leave.leave_id.request_date_to if leave.leave_id.request_date_to <= payslip_end_date else payslip_end_date
                    #Dias
                    vac_days_in_payslip = 0
                    holidays = 0
                    business_days = 0
                    days_31_b = 0
                    days_31_h = 0
                    while initial_date <= end_date:
                        vac_days_in_payslip += 1
                        if not initial_date.weekday() in lst_days:
                            # Obtener dias festivos parametrizados
                            obj_holidays = self.env['zue.holidays'].search([('date', '=', initial_date)])
                            if obj_holidays:
                                holidays += 1
                                days_31_h += 1 if initial_date.day == 31 else 0
                            else:
                                business_days += 1
                                days_31_b += 1 if initial_date.day == 31 else 0
                        else:
                            holidays += 1
                            days_31_h += 1 if initial_date.day == 31 else 0
                        initial_date = initial_date + timedelta(days=1)

                    leaves['ORIGINAL_'+leave.work_entry_type_id.code] = leave_number_of_days
                    leaves['ORIGINAL_HOLIDAYS' + leave.work_entry_type_id.code] = leaves['HOLIDAYS' + leave.work_entry_type_id.code]
                    leaves['ORIGINAL_BUSINESS' + leave.work_entry_type_id.code] = leaves['BUSINESS' + leave.work_entry_type_id.code]
                    # Día 31 no se paga
                    leaves[leave.work_entry_type_id.code] = (business_days - days_31_b) + (holidays - days_31_h)
                    leaves['HOLIDAYS' + leave.work_entry_type_id.code] = holidays - days_31_h
                    leaves['BUSINESS' + leave.work_entry_type_id.code] = business_days - days_31_b
                    leaves['31HOLIDAYS' + leave.work_entry_type_id.code] = days_31_h
                    leaves['31BUSINESS' + leave.work_entry_type_id.code] = days_31_b

                leaves_time.append(leaves)
                leave_time_ids.append(leave.leave_id.id)

        #Vacaciones Remuneradas
        if len(self.paid_vacation_ids) > 0:
            for paid in self.paid_vacation_ids.sorted(key=lambda w:w.start_date_paid_vacation):
                leaves = {}

                leave_number_of_days = paid.paid_vacation_days
                leaves['IDPAID'] = paid.id
                leaves['VACREMUNERADAS'] = leave_number_of_days
                leaves['DATE'] = paid.start_date_paid_vacation

                leaves_money.append(leaves)

        '''
        Validar que no queden las deducciones en la nómina si ya estan en vacaciones
        '''

        #Calcular antiguedad del empleado
        antiquity_employee = relativedelta(fields.Date.today() , version.contract_date_start).years

        if localdict == None:
            localdict = {
                **self._get_base_local_dict(),
                **{
                    'categories': BrowsableObject(employee.id, {}, self.env),
                    'rules_computed': BrowsableObject(employee.id, {}, self.env),
                    'rules': BrowsableObject(employee.id, rules_dict, self.env),
                    'payslip': Payslips(employee.id, self, self.env),
                    'worked_days': WorkedDays(employee.id, worked_days_dict, self.env),
                    'inputs': InputLine(employee.id, inputs_dict, self.env),
                    'leaves':  BrowsableObject(employee.id, leaves, self.env),
                    'employee': employee,
                    'version': version,
                    'annual_parameters': annual_parameters,
                    'antiquity_employee': antiquity_employee,
                    'inherit_contrato':inherit_contrato,
                    'values_base_vacremuneradas': 0,
                    'values_base_vacdisfrutadas': 0,
                }
            }
        else:
            localdict.update({
                'antiquity_employee': antiquity_employee,
                'inherit_contrato':inherit_contrato,})

        #Ejecutar las reglas salariales y su respectiva lógica
        for rule in sorted(self.struct_id.rule_ids, key=lambda x: x.sequence):
            if inherit_contrato != 0 and rule.code in ('VACDISFRUTADAS', 'VACREMUNERADAS'):
                continue
            localdict.update({
                'result': None,
                'result_qty': 1.0,
                'result_rate': 100,
                'result_base': None,
                'result_calculation_components': None,
                'result_calculation_formula': None,
            })
            if rule._satisfy_condition(localdict):
                if rule.code == 'VACDISFRUTADAS' and inherit_contrato == 0 and (self.get_pay_vacations_in_payroll() == False or inherit_nomina!=0):
                    initial_accrual_date = False
                    final_accrual_date = False
                    for leaves in leaves_time:
                        if inherit_nomina != 0:
                            id_leave = leaves.get('IDLEAVE')
                            obj_leave = self.env['hr.leave'].search([('id', '=', id_leave)])
                            days_vacations = leaves.get('VACDISFRUTADAS',0)
                            days_vacations_business = leaves.get('BUSINESSVACDISFRUTADAS',0)
                            days_vacations_31_business = leaves.get('31BUSINESSVACDISFRUTADAS',0)
                            days_vacations_holidays = leaves.get('HOLIDAYSVACDISFRUTADAS',0)
                            days_vacations_31_holidays = leaves.get('31HOLIDAYSVACDISFRUTADAS',0)
                        else:
                            id_leave = leaves.get('IDLEAVE')
                            obj_leave = self.env['hr.leave'].search([('id', '=', id_leave)])
                            obj_leave_equals = self.env['hr.leave'].search([('state','=','validate'),('employee_id','=',employee.id),('id','!=',id_leave),('is_vacation','=',True),('request_date_from', '>=', obj_leave.request_date_from),('request_date_to', '<=', obj_leave.request_date_to)])
                            days_vacations = obj_leave.number_of_days if obj_leave.business_days + obj_leave.days_31_business == 0 else obj_leave.business_days + obj_leave.days_31_business
                            days_vacations_business = obj_leave.business_days
                            days_vacations_31_business = obj_leave.days_31_business
                            days_vacations_holidays = obj_leave.holidays
                            days_vacations_31_holidays = obj_leave.days_31_holidays
                            for leave_equals in obj_leave_equals:
                                days_vacations += leave_equals.number_of_days if leave_equals.business_days + leave_equals.days_31_business == 0 else leave_equals.business_days + leave_equals.days_31_business
                                days_vacations_business += leave_equals.business_days
                                days_vacations_31_business += leave_equals.days_31_business
                                days_vacations_holidays += leave_equals.holidays
                                days_vacations_31_holidays += leave_equals.days_31_holidays
                            #Remuneradas
                            for paid_vacation in self.paid_vacation_ids:
                                if obj_leave.request_date_from:
                                    if paid_vacation.start_date_paid_vacation >= obj_leave.request_date_from and paid_vacation.end_date_paid_vacation <= obj_leave.request_date_to:
                                        days_vacations += paid_vacation.paid_vacation_days

                        localdict.update({'leaves':  BrowsableObject(employee.id, leaves, self.env)})
                        amount, qty, rate = self.compute_salary_rule_amount(rule, localdict)
                        rule_detail = self.take_rule_calculation_detail(localdict)
                        # Liquidación de vacaciones: se paga el día 31
                        if inherit_nomina != 0:
                            qty = float(days_vacations_business or 0) + float(days_vacations_holidays or 0)
                        else:
                            qty = (float(days_vacations_business or 0) + float(days_vacations_holidays or 0) + float(days_vacations_31_business or 0) + float(days_vacations_31_holidays or 0))
                        # No redondear el día: así base = día×30 queda cerrada (ej. 2.500.000); el total sí se redondea
                        vacation_amount_base = rule_detail.get('amount_base') or (amount * 30)
                        #check if there is already a rule computed with that code
                        previous_amount = rule.code in localdict and localdict[rule.code] or 0.0
                        #set/overwrite the amount computed for this rule in the localdict
                        tot_rule_original = (amount * qty * rate / 100.0)
                        part_decimal, part_value = math.modf(tot_rule_original)
                        tot_rule = amount * qty * rate / 100.0
                        if part_decimal >= 0.5 and math.modf(tot_rule)[1] == part_value:
                            tot_rule = (part_value + 1) + previous_amount
                        else:
                            tot_rule = tot_rule + previous_amount
                        tot_rule = round(tot_rule, 0)
                        localdict[rule.code] = tot_rule
                        rules_dict[rule.code] = rule
                        # sum the amount for its salary category
                        localdict = _sum_salary_rule_category(localdict, rule.category_id, tot_rule - previous_amount)
                        localdict = _sum_salary_rule(localdict, rule, tot_rule)
                        #Calculo fechas de causacion
                        if initial_accrual_date and final_accrual_date:
                            initial_accrual_date = final_accrual_date + timedelta(days=1)
                            dias_ausencias = sum([i.number_of_days for i in self.env['hr.leave'].search(
                                [('date_from', '>=', initial_accrual_date), ('date_to', '<=', self.date_to),
                                 ('state', '=', 'validate'), ('employee_id', '=', self.employee_id.id),
                                 ('unpaid_absences', '=', True)])])
                            dias_ausencias += sum([i.days for i in self.env['hr.absence.history'].search(
                                [('star_date', '>=', initial_accrual_date), ('end_date', '<=', self.date_to),
                                 ('employee_id', '=', self.employee_id.id),
                                 ('leave_type_id.unpaid_absences', '=', True)])])
                            days = ((days_vacations_business+days_vacations_31_business) * 360) / 15
                            final_accrual_date = self.computeFinalAccrualDate360(
                                initial_accrual_date, int(days) + int(dias_ausencias))
                        else:
                            obj_vacation = self.env['hr.vacation'].search([('employee_id', '=', employee.id)])
                            if obj_vacation:
                                query = 'Select Max(final_accrual_date) as final_accrual_date From hr_vacation Where employee_id = '+ str(employee.id)

                                self.env.cr.execute(query)
                                result_query = self.env.cr.fetchone()
                                accrual_date = result_query[0] + timedelta(days=1)
                                accrual_date = accrual_date if accrual_date >= version.contract_date_start else version.contract_date_start
                            else:
                                accrual_date = version.contract_date_start

                            #fecha inicial causación
                            initial_accrual_date = accrual_date
                            #fecha final causación
                            dias_ausencias = sum([i.number_of_days for i in self.env['hr.leave'].search(
                                [('date_from', '>=', initial_accrual_date), ('date_to', '<=', self.date_to),
                                 ('state', '=', 'validate'), ('employee_id', '=', self.employee_id.id),
                                 ('unpaid_absences', '=', True)])])
                            dias_ausencias += sum([i.days for i in self.env['hr.absence.history'].search(
                                [('star_date', '>=', initial_accrual_date), ('end_date', '<=', self.date_to),
                                 ('employee_id', '=', self.employee_id.id),
                                 ('leave_type_id.unpaid_absences', '=', True)])])
                            days = ((days_vacations_business+days_vacations_31_business) * 360) / 15
                            final_accrual_date = self.computeFinalAccrualDate360(
                                initial_accrual_date, int(days) + int(dias_ausencias))

                        # create/overwrite the rule in the temporary results
                        if amount != 0:
                            result[str(id_leave)+'_'+rule.code] = {
                                'sequence': rule.sequence,
                                'code': rule.code,
                                'name': rule.name,
                                'note': rule.note,
                                'initial_accrual_date': initial_accrual_date,
                                'final_accrual_date': final_accrual_date,
                                'amount_base': vacation_amount_base,
                                'z_calculation_base_components': [
                                    {
                                        'name': _('Valor día'),
                                        'amount': amount,
                                        'origin': _('regla'),
                                        'motive': _('Cálculo realizado por la regla salarial (sin redondear el día)'),
                                        'period_from': initial_accrual_date.isoformat() if initial_accrual_date else False,
                                        'period_to': final_accrual_date.isoformat() if final_accrual_date else False,
                                    },
                                    {
                                        'name': _('Equivalente mensual (× 30)'),
                                        'amount': vacation_amount_base,
                                        'origin': _('regla'),
                                        'motive': _('Valor día × 30'),
                                        'period_from': initial_accrual_date.isoformat() if initial_accrual_date else False,
                                        'period_to': final_accrual_date.isoformat() if final_accrual_date else False,
                                    },
                                ],
                                'business_units': days_vacations_business,
                                'business_31_units': days_vacations_31_business,
                                'holiday_units': days_vacations_holidays,
                                'holiday_31_units': days_vacations_31_holidays,
                                'salary_rule_id': rule.id,
                                'version_id': version.id,
                                'employee_id': employee.id,
                                'amount': amount,
                                'quantity': qty,
                                'rate': rate,
                                'total': self._get_payslip_line_total(amount, qty, rate, rule),
                                'slip_id': self.id,
                                #Info vacaciones
                                'vacation_departure_date': obj_leave.request_date_from,
                                'vacation_return_date': obj_leave.request_date_to,
                                'vacation_leave_id': obj_leave.id,
                            }
                elif rule.code == 'VACREMUNERADAS' and inherit_contrato == 0:
                    initial_accrual_date = False
                    final_accrual_date = False
                    for leaves in leaves_money:
                        id_leave = leaves.get('IDPAID')
                        obj_leave_equals = self.env['hr.leave'].search([('state','=','validate'),('employee_id','=',employee.id),('is_vacation','=',True),('request_date_from', '=', leaves.get('DATE'))])  #('request_date_to', '<=', obj_leave.request_date_to)
                        days_vacations = leaves.get('VACREMUNERADAS')
                        if pay_vacations_in_payroll == False:
                            for leave_equals in obj_leave_equals:
                                days_vacations += leave_equals.number_of_days if leave_equals.business_days + leave_equals.days_31_business == 0 else leave_equals.business_days + leave_equals.days_31_business

                        localdict.update({'leaves':  BrowsableObject(employee.id, leaves, self.env)})
                        amount, qty, rate = self.compute_salary_rule_amount(rule, localdict)
                        rule_detail = self.take_rule_calculation_detail(localdict)
                        # No redondear el día: así base = día×30 queda cerrada; el total sí se redondea
                        vacation_amount_base = rule_detail.get('amount_base') or (amount * 30)
                        #check if there is already a rule computed with that code
                        previous_amount = rule.code in localdict and localdict[rule.code] or 0.0
                        #set/overwrite the amount computed for this rule in the localdict
                        tot_rule_original = (amount * qty * rate / 100.0)
                        part_decimal, part_value = math.modf(tot_rule_original)
                        tot_rule = amount * qty * rate / 100.0
                        if part_decimal >= 0.5 and math.modf(tot_rule)[1] == part_value:
                            tot_rule = (part_value + 1) + previous_amount
                        else:
                            tot_rule = tot_rule + previous_amount
                        tot_rule = round(tot_rule, 0)
                        localdict[rule.code] = tot_rule
                        rules_dict[rule.code] = rule
                        # sum the amount for its salary category
                        localdict = _sum_salary_rule_category(localdict, rule.category_id, tot_rule - previous_amount)
                        localdict = _sum_salary_rule(localdict, rule, tot_rule)
                        #Calculo fechas de causacion
                        if initial_accrual_date and final_accrual_date:
                            initial_accrual_date = final_accrual_date + timedelta(days=1)
                            dias_ausencias = sum([i.number_of_days for i in self.env['hr.leave'].search(
                                [('date_from', '>=', initial_accrual_date), ('date_to', '<=', self.date_to),
                                 ('state', '=', 'validate'), ('employee_id', '=', self.employee_id.id),
                                 ('unpaid_absences', '=', True)])])
                            dias_ausencias += sum([i.days for i in self.env['hr.absence.history'].search(
                                [('star_date', '>=', initial_accrual_date), ('end_date', '<=', self.date_to),
                                 ('employee_id', '=', self.employee_id.id),
                                 ('leave_type_id.unpaid_absences', '=', True)])])
                            days = (days_vacations * 360) / 15
                            final_accrual_date = self.computeFinalAccrualDate360(
                                initial_accrual_date, int(days) + int(dias_ausencias))
                        else:
                            obj_vacation = self.env['hr.vacation'].search([('employee_id', '=', employee.id)])
                            if obj_vacation:
                                query = 'Select Max(final_accrual_date) as final_accrual_date From hr_vacation Where employee_id = '+ str(employee.id)

                                self.env.cr.execute(query)
                                result_query = self.env.cr.fetchone()
                                accrual_date = result_query[0] + timedelta(days=1)
                                accrual_date = accrual_date if accrual_date >= version.contract_date_start else version.contract_date_start
                            else:
                                accrual_date = version.contract_date_start

                            #fecha inicial causación
                            initial_accrual_date = accrual_date
                            #fecha final causación
                            dias_ausencias = sum([i.number_of_days for i in self.env['hr.leave'].search(
                                [('date_from', '>=', initial_accrual_date), ('date_to', '<=', self.date_to),
                                 ('state', '=', 'validate'), ('employee_id', '=', self.employee_id.id),
                                 ('unpaid_absences', '=', True)])])
                            dias_ausencias += sum([i.days for i in self.env['hr.absence.history'].search(
                                [('star_date', '>=', initial_accrual_date), ('end_date', '<=', self.date_to),
                                 ('employee_id', '=', self.employee_id.id),
                                 ('leave_type_id.unpaid_absences', '=', True)])])
                            days = (days_vacations * 360) / 15
                            final_accrual_date = self.computeFinalAccrualDate360(
                                initial_accrual_date, int(days) + int(dias_ausencias))

                        # create/overwrite the rule in the temporary results
                        if amount != 0:
                            result[str(id_leave)+'_'+rule.code] = {
                                'sequence': rule.sequence,
                                'code': rule.code,
                                'name': rule.name,
                                'note': rule.note,
                                'initial_accrual_date': initial_accrual_date,
                                'final_accrual_date': final_accrual_date,
                                'amount_base': vacation_amount_base,
                                'z_calculation_base_components': [
                                    {
                                        'name': _('Valor día'),
                                        'amount': amount,
                                        'origin': _('regla'),
                                        'motive': _('Cálculo realizado por la regla salarial (sin redondear el día)'),
                                        'period_from': initial_accrual_date.isoformat() if initial_accrual_date else False,
                                        'period_to': final_accrual_date.isoformat() if final_accrual_date else False,
                                    },
                                    {
                                        'name': _('Equivalente mensual (× 30)'),
                                        'amount': vacation_amount_base,
                                        'origin': _('regla'),
                                        'motive': _('Valor día × 30'),
                                        'period_from': initial_accrual_date.isoformat() if initial_accrual_date else False,
                                        'period_to': final_accrual_date.isoformat() if final_accrual_date else False,
                                    },
                                ],
                                'salary_rule_id': rule.id,
                                'version_id': version.id,
                                'employee_id': employee.id,                        
                                'amount': amount,
                                'quantity': qty,
                                'rate': rate,
                                'total': self._get_payslip_line_total(amount, qty, rate, rule),
                                'slip_id': self.id,
                            }
                else:
                    amount, qty, rate = self.compute_salary_rule_amount(rule, localdict)
                    rule_detail = self.take_rule_calculation_detail(localdict)
                    dias_ausencias,amount_base = 0,0
                    initial_accrual_date = False
                    final_accrual_date = False
                    base_components = []

                    if rule.code == 'VACCONTRATO' and inherit_contrato != 0:
                        # En liquidación de contrato no generar línea si el histórico tiene fecha de causación
                        # posterior a la fecha de liquidación (vacaciones ya cubiertas en liquidación previa)
                        if self.date_liquidacion:
                            last_vacation_history = self.env['hr.vacation'].search(
                                [('employee_id', '=', version.employee_id.id), ('version_id', '=', version.id),
                                 ('final_accrual_date', '!=', False)],
                                order='final_accrual_date desc', limit=1)
                            if (last_vacation_history.final_accrual_date and last_vacation_history.final_accrual_date > self.date_liquidacion):
                                if not self.env.context.get('z_vacation_contract_line_zero'):
                                    self.z_vacation_contract_line_skip = True
                                    continue
                        holidays_based_period_caused = employee.company_id.z_holidays_based_period_caused
                        if holidays_based_period_caused:
                            self.env['hr.vacation.period.caused'].search([('z_slip_id', '=', self.id)]).unlink()
                            # 1. Obtener fecha final de causacion de vacaciones y/o fecha inicial de contrato
                            retirement_date = version.retirement_date
                            date_vacation = version.contract_date_start
                            if retirement_date == False:
                                obj_vacation = self.env['hr.vacation'].search(
                                    [('employee_id', '=', version.employee_id.id), ('version_id', '=', version.id),
                                     ('final_accrual_date', '<', self.date_liquidacion), ('departure_date', '<=', self.date_liquidacion)])
                            else:
                                if retirement_date >= self.date_liquidacion:
                                    obj_vacation = self.env['hr.vacation'].search(
                                        [('employee_id', '=', version.employee_id.id),
                                         ('version_id', '=', version.id), ('final_accrual_date', '<', self.date_liquidacion),
                                         ('departure_date', '<=', self.date_liquidacion)])
                                else:
                                    obj_vacation = self.env['hr.vacation'].search(
                                        [('employee_id', '=', version.employee_id.id),
                                         ('version_id', '=', version.id),
                                         ('final_accrual_date', '<', retirement_date),
                                         ('departure_date', '<=', retirement_date)])
                            if obj_vacation:
                                for history in sorted(obj_vacation, key=lambda x: x.final_accrual_date):
                                    if history.leave_id:
                                        if history.leave_id.holiday_status_id.unpaid_absences == False:
                                            date_vacation = history.final_accrual_date + timedelta(
                                                days=1) if history.final_accrual_date > date_vacation else date_vacation
                                    else:
                                        date_vacation = history.final_accrual_date + timedelta(
                                            days=1) if history.final_accrual_date > date_vacation else date_vacation
                            # 2. Obtener las fechas de los periodos a causar
                            initial_accrual_date = date_vacation
                            final_accrual_date = self.date_liquidacion
                            lst_period_caused = []
                            i_period_caused = 0
                            while date_vacation < final_accrual_date:
                                start_date_vacation = date_vacation+timedelta(days=i_period_caused)
                                date_vacation = date_vacation+relativedelta(years=1)
                                date_vacation = final_accrual_date if date_vacation >= final_accrual_date else date_vacation
                                lst_period_caused.append((start_date_vacation, date_vacation))
                                i_period_caused = 1
                            # 3. Obtener los valores de salarios, variable y total a liquidar por cada periodo causado
                            amount = 0
                            amount_base = 0
                            qty = 1
                            dias_ausencias = 0
                            for period_caused in lst_period_caused:
                                wage_period_caused = version.get_wage_in_date(period_caused[1])
                                variable_period_caused = Payslips(employee.id, self, self.env).get_accumulated_vacation_money(period_caused[1], period_caused[0])
                                days_period_caused = self.dias360(period_caused[0], period_caused[1])
                                dict_period_caused = {
                                    'z_slip_id': self.id,
                                    'z_date_start': period_caused[0],
                                    'z_date_end': period_caused[1],
                                    'z_wage': wage_period_caused,
                                    'z_daily_wage': wage_period_caused/30,
                                    'z_variable': variable_period_caused,
                                    'z_daily_variable': variable_period_caused/days_period_caused,
                                }
                                if days_period_caused > 360:
                                    days_period_caused = 360
                                period_monthly_base = wage_period_caused + (variable_period_caused * 30 / days_period_caused)
                                dict_period_caused['z_base'] = version.get_vacation_base_amount(period_monthly_base, annual_parameters) / 30
                                dict_period_caused['z_amount'] = dict_period_caused['z_base']*((days_period_caused*15)/360)
                                amount += dict_period_caused['z_amount']
                                self.env['hr.vacation.period.caused'].create(dict_period_caused)
                        else:
                            amount_base = amount
                            initial_accrual_date = self.date_vacaciones
                            final_accrual_date = self.date_liquidacion
                            acumulados_promedio = 0
                            dias_trabajados = self.dias360(self.date_vacaciones, self.date_liquidacion)
                            dias_ausencias =  sum([i.number_of_days for i in self.env['hr.leave'].search([('date_from','>=',self.date_vacaciones),('date_to','<=',self.date_liquidacion),('state','=','validate'),('employee_id','=',self.employee_id.id),('unpaid_absences','=',True)])])
                            dias_ausencias += sum([i.days for i in self.env['hr.absence.history'].search([('star_date', '>=', self.date_vacaciones), ('end_date', '<=', self.date_liquidacion),('employee_id', '=', self.employee_id.id), ('leave_type_id.unpaid_absences', '=', True)])])
                            dias_liquidacion = dias_trabajados - dias_ausencias

                            if (self.date_liquidacion - version.contract_date_start).days <= 365:
                                dias_contract = self.dias360(version.contract_date_start, self.date_liquidacion)#int((self.date_liquidacion - contract.date_start).days)-1
                                if dias_contract > 0:
                                    acumulados_promedio = (amount_base/dias_contract)*30 # dias_liquidacion // HISTORIA: Promedio de la base variable no tome ausentismos
                                else:
                                    acumulados_promedio = 0
                            else:
                                acumulados_promedio = amount_base/12

                            # wage = 0
                            # if contract.subcontract_type not in ('obra_parcial', 'obra_integral'):
                            #     wage = contract.wage
                            wage = 0
                            obj_wage = self.env['hr.contract.change.wage'].search([('version_id', '=', version.id), ('date_start', '<', self.date_to)])
                            for change in sorted(obj_wage, key=lambda x: x.date_start):  # Obtiene el ultimo salario vigente antes de la fecha de liquidacion
                                wage = change.wage

                            if version.subcontract_type not in ('obra_parcial', 'obra_integral'):
                                wage = version.wage if wage == 0 else wage
                            else:
                                wage = 0

                            amount_base = version.get_vacation_base_amount(wage + acumulados_promedio, annual_parameters)

                            amount = round(amount_base / 720, 0) if round_payroll == False else amount_base / 720
                            qty = dias_liquidacion
                            period_start_s = self.date_vacaciones.isoformat() if self.date_vacaciones else False
                            period_end_s = self.date_liquidacion.isoformat() if self.date_liquidacion else False
                            if acumulados_promedio and (self.date_liquidacion - version.contract_date_start).days <= 365:
                                vars_motive = _(
                                    'Promedio: (base / días de contrato) × 30 = %(result)s'
                                ) % {'result': int(round(acumulados_promedio or 0.0))}
                            elif acumulados_promedio:
                                vars_motive = _(
                                    'Promedio anual: base / 12 = %(result)s'
                                ) % {'result': int(round(acumulados_promedio or 0.0))}
                            else:
                                vars_motive = _('Sin acumulado de variables; promedio en $0')
                            base_components = [
                                {
                                    'name': _('Salario vigente'),
                                    'amount': wage,
                                    'origin': _('contrato'),
                                    'motive': (
                                        _('Salario vigente del contrato a la fecha de liquidación')
                                        if wage else _('Sin salario (subcontrato obra)')
                                    ),
                                    'period_from': period_start_s,
                                    'period_to': period_end_s,
                                },
                                {
                                    'name': _('Promedio variables'),
                                    'amount': acumulados_promedio,
                                    'origin': _('novedades'),
                                    'motive': vars_motive,
                                    'period_from': period_start_s,
                                    'period_to': period_end_s,
                                },
                            ]

                    amount = round(amount,0) if round_payroll == False else round(amount, 2) #Se redondean los decimales de todas las reglas
                    #check if there is already a rule computed with that code
                    previous_amount = rule.code in localdict and localdict[rule.code] or 0.0
                    #set/overwrite the amount computed for this rule in the localdict
                    tot_rule_original = (amount * qty * rate / 100.0)
                    part_decimal, part_value = math.modf(tot_rule_original)
                    tot_rule = amount * qty * rate / 100.0
                    if part_decimal >= 0.5 and math.modf(tot_rule)[1] == part_value:
                        tot_rule = (part_value + 1) + previous_amount
                    else:
                        tot_rule = tot_rule + previous_amount
                    tot_rule = round(tot_rule, 0)
                    localdict[rule.code] = tot_rule
                    rules_dict[rule.code] = rule
                    # sum the amount for its salary category
                    localdict = _sum_salary_rule_category(localdict, rule.category_id, tot_rule - previous_amount) 
                    localdict = _sum_salary_rule(localdict, rule, tot_rule)
                    # create/overwrite the rule in the temporary results
                    if amount != 0:                    
                        result[rule.code] = {
                            'sequence': rule.sequence,
                            'code': rule.code,
                            'name': rule.name,
                            'note': rule.note,
                            'salary_rule_id': rule.id,
                            'version_id': version.id,
                            'employee_id': employee.id, 
                            'initial_accrual_date': initial_accrual_date,
                            'final_accrual_date': final_accrual_date,
                            'amount_base': amount_base,
                            'z_calculation_base_components': base_components or rule_detail.get('z_calculation_base_components'),
                            'amount': amount,
                            'quantity': qty,
                            'rate': rate,
                            'total': self._get_payslip_line_total(amount, qty, rate, rule),
                            'days_unpaid_absences':dias_ausencias,
                            'slip_id': self.id,
                        }
        
        #Ejecutar reglas salariales de la nómina de pago regular
        if inherit_contrato == 0 and inherit_nomina == 0:
            obj_struct_payroll = self.env['hr.payroll.structure'].search([('process','=','nomina')])
            struct_original = self.struct_id.id
            self.struct_id = obj_struct_payroll.id
            result_payroll = self._get_payslip_lines(inherit_vacation=1,localdict=localdict)
            self.struct_id = struct_original
        
            result_finally = {**result,**result_payroll}        
            #Retornar resultado final de la liquidación de nómina
            return result_finally.values()  
        else:
            return localdict,result           