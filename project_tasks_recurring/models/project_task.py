from odoo import fields, models


class ProjectTask(models.Model):
    _inherit = 'project.task'

    recurring_task_id = fields.Many2one(
        'project.task.recurring', string='Recurring Task Template', readonly=True, copy=False)
