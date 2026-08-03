from odoo import fields, models


class ProjectTaskType(models.Model):
    _inherit = 'project.task.type'

    include_in_hours_forecast = fields.Boolean(
        string='Include in Hours Forecast', default=True,
        help="Whether tasks in this stage are taken into account when calculating "
             "predicted end dates. Uncheck for stages that shouldn't count towards "
             "the queue, e.g. Done or Cancelled.")
