from odoo import fields, models


class ProjectTaskHoursLine(models.Model):
    _name = 'project.task.hours.line'
    _description = 'Task Done Hours Entry'
    _order = 'date desc, id desc'

    task_id = fields.Many2one('project.task', required=True, ondelete='cascade', index=True)
    date = fields.Date(default=fields.Date.context_today, required=True)
    hours = fields.Float(required=True)
    description = fields.Char()
    user_id = fields.Many2one('res.users', default=lambda self: self.env.user)
