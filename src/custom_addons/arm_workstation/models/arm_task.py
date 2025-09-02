from datetime import datetime
import re

from odoo import models, fields, api


class ArmTask(models.Model):
    _name = 'arm.task'
    _description = 'Production Task for Operator'
    _order = 'id desc'

    name = fields.Char(string='Task Name', required=True)
    state = fields.Selection([
        ('ready', 'Готово к работе'),
        ('progress', 'В работе'),
        ('done', 'Готово'),
        ('scrap', 'Брак')
    ], string='Status', default='ready', readonly=True)

    user_id = fields.Many2one('res.users', string='Operator', readonly=True)
    date_start = fields.Datetime(string='Start Date', readonly=True)
    date_end = fields.Datetime(string='End Date', readonly=True)
    scrap_reason = fields.Text(string='Причина брака', readonly=True)

    def action_take(self):
        for task in self:
            if task.state == 'ready':
                task.write({
                    'state': 'progress',
                    'user_id': self.env.user.id,
                    'date_start': datetime.now(),
                })
        return False

    def action_done(self):
        for task in self:
            if task.state == 'progress':
                task.write({
                    'state': 'done',
                    'date_end': datetime.now(),
                })
        return False

    @staticmethod
    def check_task_name(name: str):
        prefix = "ПЕРЕДЕЛКА"

        if name.startswith(prefix):
            match = re.match(r"ПЕРЕДЕЛКА(\d*):?\s*(.*)", name)
            if match:
                number_str, rest = match.groups()
                if number_str:
                    new_number = int(number_str) + 1
                    return f"ПЕРЕДЕЛКА{new_number}: {rest}"
                else:
                    return f"ПЕРЕДЕЛКА2: {rest}"

        return f"ПЕРЕДЕЛКА1: {name}"

    def action_scrap(self):
        return {
            'type': 'ir.actions.act_window',
            'name': 'Указать причину брака',
            'res_model': 'arm.task.scrap.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {'default_task_id': self.id},
        }

    def _process_scrap(self, reason):
        """Внутренний метод для обработки брака"""
        for task in self:
            if task.state in ['progress', 'ready']:
                task.write({
                    'state': 'scrap',
                    'date_end': datetime.now(),
                    'scrap_reason': reason,
                })

                new_name = self.check_task_name(task.name)

                new_task_vals = {
                    'name': new_name,
                    'state': 'ready',
                }

                if hasattr(task, 'product_id') and task.product_id:
                    new_task_vals['product_id'] = task.product_id.id
                if hasattr(task, 'qty_to_do') and task.qty_to_do:
                    new_task_vals['qty_to_do'] = task.qty_to_do

                self.env['arm.task'].create(new_task_vals)

    def action_view_details(self):
        return {
            'type': 'ir.actions.act_window',
            'res_model': 'arm.task',
            'view_mode': 'form',
            'res_id': self.id,
            'target': 'current',
        }

    def action_view_files(self):
        action = self.env['ir.actions.act_window']._for_xml_id('base.action_attachment')
        action['domain'] = [('res_model', '=', 'arm.task'), ('res_id', 'in', self.ids)]
        action['context'] = {
            'default_res_model': 'arm.task',
            'default_res_id': self.id,
        }
        return action
