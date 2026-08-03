from odoo import api, fields, models


class ProjectMilestone(models.Model):
    _inherit = 'project.milestone'

    hours_forecast_enabled = fields.Boolean(
        related='project_id.hours_forecast_enabled', string='Enable Hours Forecast',
        help="Used to hide this module's fields on milestones whose project has "
             "hours forecasting turned off.")

    predicted_end_date = fields.Date(
        compute='_compute_predicted_end_date', store=True, string='Predicted End Date',
        help="Estimated date by which every task assigned to this milestone will be "
             "completed, i.e. the latest predicted end date among its tasks.")

    planned_hours = fields.Float(
        compute='_compute_hours', store=True, string='Planned Hours',
        help="Sum of planned hours of every task assigned to this milestone.")
    done_hours = fields.Float(
        compute='_compute_hours', store=True, string='Done Hours',
        help="Sum of done hours of every task assigned to this milestone.")

    @api.depends('task_ids.predicted_end_date')
    def _compute_predicted_end_date(self):
        for milestone in self:
            dates = [d for d in milestone.task_ids.mapped('predicted_end_date') if d]
            milestone.predicted_end_date = max(dates) if dates else False

    @api.depends('task_ids.allocated_hours', 'task_ids.done_hours')
    def _compute_hours(self):
        for milestone in self:
            milestone.planned_hours = sum(milestone.task_ids.mapped('allocated_hours'))
            milestone.done_hours = sum(milestone.task_ids.mapped('done_hours'))
