from odoo import api, fields, models


class ProjectProject(models.Model):
    _inherit = 'project.project'

    hours_forecast_enabled = fields.Boolean(
        string='Enable Hours Forecast', default=True,
        help="Whether predicted start/end dates are computed for this project's tasks and "
             "shown on tasks, milestones, the project itself and the Gantt view. Turn off "
             "for projects where the queue-based forecast doesn't make sense; done/planned "
             "hours tracking keeps working either way.")

    weekly_hours_capacity = fields.Float(
        string='Weekly Hours Capacity', default=40.0,
        help="Average hours available per week to work on this project's tasks. "
             "Used to estimate each task's predicted end date from its position "
             "in the kanban order (stage, then priority/sequence/deadline).")

    predicted_end_date = fields.Date(
        compute='_compute_predicted_end_date', store=True, string='Predicted End Date',
        help="Estimated date by which every task (and sub-task) of this project will be "
             "completed, i.e. the latest predicted end date among all of its tasks.")

    planned_hours = fields.Float(
        compute='_compute_hours', store=True, string='Planned Hours',
        help="Sum of planned hours of every task (and sub-task) of this project.")
    done_hours = fields.Float(
        compute='_compute_hours', store=True, string='Done Hours',
        help="Sum of done hours of every task (and sub-task) of this project.")

    @api.depends('task_ids.predicted_end_date')
    def _compute_predicted_end_date(self):
        for project in self:
            dates = [d for d in project.task_ids.mapped('predicted_end_date') if d]
            project.predicted_end_date = max(dates) if dates else False

    @api.depends('task_ids.allocated_hours', 'task_ids.done_hours')
    def _compute_hours(self):
        for project in self:
            project.planned_hours = sum(project.task_ids.mapped('allocated_hours'))
            project.done_hours = sum(project.task_ids.mapped('done_hours'))
