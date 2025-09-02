from odoo import models, fields, api
from odoo.exceptions import UserError


class ArmTaskScrapWizard(models.TransientModel):
    _name = 'arm.task.scrap.wizard'
    _description = 'Wizard for specifying scrap reason'

    task_id = fields.Many2one('arm.task', string='Задача', required=True)
    reason = fields.Text(string='Причина брака', required=True)

    @api.model
    def default_get(self, fields_list):
        defaults = super().default_get(fields_list)
        if self._context.get('default_task_id'):
            defaults['task_id'] = self._context['default_task_id']
        return defaults

    def action_confirm_scrap(self):
        self.ensure_one()
        if not self.reason:
            raise UserError('Пожалуйста, укажите причину брака')

        self.task_id._process_scrap(self.reason)
        return {'type': 'ir.actions.act_window_close'}