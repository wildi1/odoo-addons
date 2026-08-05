from odoo import _, fields, models
from odoo.exceptions import UserError


class ProjectTaskHoursWizard(models.TransientModel):
    _name = 'project.task.hours.wizard'
    _description = 'Add Done Hours'

    task_id = fields.Many2one('project.task', required=True)
    hours = fields.Float(required=True, default=1.0)
    description = fields.Char()

    def action_confirm(self):
        self.ensure_one()
        if self.hours <= 0:
            raise UserError(_("Hours must be greater than 0."))
        self.env['project.task.hours.line'].create({
            'task_id': self.task_id.id,
            'hours': self.hours,
            'description': self.description,
        })
        return {'type': 'ir.actions.act_window_close'}
