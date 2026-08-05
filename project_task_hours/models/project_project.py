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

    weekly_hours_capacity_real_since = fields.Date(
        string='Weekly Hours Capacity (Real) Since',
        help="Only count done-hours entries logged on or after this date when computing "
             "the real weekly hours capacity below. Leave empty to count from the date of "
             "the first logged entry.")
    weekly_hours_capacity_real = fields.Float(
        compute='_compute_weekly_hours_capacity_real', store=True, string='Weekly Hours Capacity (Real)',
        help="Average hours per week actually logged as done on this project's tasks, "
             "from Weekly Hours Capacity (Real) Since (or the first done-hours entry, if "
             "that's empty) until today. Compare with Weekly Hours Capacity to see how "
             "close the forecast assumption is to reality.")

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

    @api.depends(
        'task_ids.done_hours_line_ids.hours', 'task_ids.done_hours_line_ids.date',
        'weekly_hours_capacity_real_since',
    )
    def _compute_weekly_hours_capacity_real(self):
        today = fields.Date.context_today(self)
        for project in self:
            lines = project.task_ids.done_hours_line_ids
            since = project.weekly_hours_capacity_real_since
            if since:
                lines = lines.filtered(lambda l: l.date >= since)
            if not lines:
                project.weekly_hours_capacity_real = 0.0
                continue
            start_date = since or min(lines.mapped('date'))
            weeks = max((today - start_date).days / 7.0, 1.0)
            project.weekly_hours_capacity_real = sum(lines.mapped('hours')) / weeks
