from datetime import datetime, timedelta

from odoo import api, fields, models


class ProjectTask(models.Model):
    _inherit = 'project.task'

    # Fields that decide a task's position in the per-project hours-forecast queue
    # (see _compute_predicted_dates_own). Odoo's automatic dependency graph does
    # not reliably propagate a plain write() on these to sibling tasks of the same
    # project (it only reacts to project_id.task_ids.<field> changes that arrive via
    # create()/unlink(), or via another field's own recompute e.g. remaining_hours) -
    # so write() below forces it explicitly.
    _QUEUE_ORDER_FIELDS = frozenset({'stage_id', 'priority', 'sequence', 'date_deadline', 'project_id'})

    hours_forecast_enabled = fields.Boolean(
        related='project_id.hours_forecast_enabled', string='Enable Hours Forecast',
        help="Used to hide this module's fields and buttons on tasks whose project has "
             "hours forecasting turned off.")

    done_hours_line_ids = fields.One2many(
        'project.task.hours.line', 'task_id', string='Done Hours Entries')
    done_hours = fields.Float(compute='_compute_done_hours', store=True, string='Done Hours')
    remaining_hours = fields.Float(compute='_compute_done_hours', store=True, string='Remaining Hours')

    subtask_planned_hours = fields.Float(
        compute='_compute_subtask_hours', recursive=True, store=True,
        string='Sub-tasks Planned Hours',
        help="Planned hours of the sub-tasks (and their own sub-tasks) of this task.")
    subtask_done_hours = fields.Float(
        compute='_compute_subtask_hours', recursive=True, store=True,
        string='Sub-tasks Done Hours',
        help="Done hours of the sub-tasks (and their own sub-tasks) of this task.")

    total_planned_hours = fields.Float(
        compute='_compute_total_hours', store=True, string='Total Planned Hours',
        help="Planned hours of this task and all its sub-tasks.")
    total_done_hours = fields.Float(
        compute='_compute_total_hours', store=True, string='Total Done Hours',
        help="Done hours of this task and all its sub-tasks.")
    total_remaining_hours = fields.Float(
        compute='_compute_total_hours', store=True, string='Total Remaining Hours',
        help="Remaining hours of this task and all its sub-tasks.")

    predicted_start_date_own = fields.Date(
        compute='_compute_predicted_dates_own', store=True, string='Predicted Start Date (Own Queue Position)',
        help="Estimated date work on this task's own remaining hours begins: today for the "
             "first task in the project's queue, otherwise the predicted end date of the task "
             "just ahead of it in the kanban order. Ignores sub-tasks - see predicted_start_date "
             "for that.")
    predicted_end_date_own = fields.Date(
        compute='_compute_predicted_dates_own', store=True, string='Predicted End Date (Own Queue Position)',
        help="Estimated date this task's own remaining hours will be done, based on the "
             "project's weekly hours capacity and the cumulated remaining hours of this task "
             "and every task ahead of it in the kanban order (stage right to left, then top to "
             "bottom within a stage). Tasks in stages excluded from the forecast (see the "
             "stage's 'Include in Hours Forecast' setting) don't count and get no date. "
             "Ignores sub-tasks - see predicted_end_date for that.")
    predicted_start_date = fields.Date(
        compute='_compute_predicted_dates', store=True, recursive=True, string='Predicted Start Date',
        help="Estimated start date: the earlier of this task's own queue-position estimate "
             "and the predicted start dates of all its sub-tasks.")
    predicted_end_date = fields.Date(
        compute='_compute_predicted_dates', store=True, recursive=True, string='Predicted End Date',
        help="Estimated completion date: the later of this task's own queue-position estimate "
             "and the predicted end dates of all its sub-tasks, since a task isn't really done "
             "before its sub-tasks are.")

    @api.depends('allocated_hours', 'done_hours_line_ids.hours')
    def _compute_done_hours(self):
        for task in self:
            done = sum(task.done_hours_line_ids.mapped('hours'))
            task.done_hours = done
            task.remaining_hours = max(task.allocated_hours - done, 0.0)

    @api.depends('child_ids.allocated_hours', 'child_ids.subtask_planned_hours',
                 'child_ids.done_hours', 'child_ids.subtask_done_hours')
    def _compute_subtask_hours(self):
        for task in self.with_context(active_test=False):
            task.subtask_planned_hours = sum(
                child.allocated_hours + child.subtask_planned_hours for child in task.child_ids)
            task.subtask_done_hours = sum(
                child.done_hours + child.subtask_done_hours for child in task.child_ids)

    @api.depends('allocated_hours', 'subtask_planned_hours', 'done_hours', 'subtask_done_hours')
    def _compute_total_hours(self):
        for task in self:
            task.total_planned_hours = task.allocated_hours + task.subtask_planned_hours
            task.total_done_hours = task.done_hours + task.subtask_done_hours
            task.total_remaining_hours = max(task.total_planned_hours - task.total_done_hours, 0.0)

    @api.depends(
        'project_id.hours_forecast_enabled',
        'project_id.weekly_hours_capacity',
        'project_id.task_ids.stage_id.sequence',
        'project_id.task_ids.stage_id.include_in_hours_forecast',
        'project_id.task_ids.priority',
        'project_id.task_ids.sequence',
        'project_id.task_ids.date_deadline',
        'project_id.task_ids.remaining_hours',
    )
    def _compute_predicted_dates_own(self):
        # Every task belonging to a project of any task in self is (re)computed here, not
        # just self: a change on one task shifts the predicted dates of every task behind
        # it in the same project's kanban order, so the whole project queue must be redone.
        # Sub-tasks are scheduled as their own queue item at their own stage/priority/sequence
        # position (not lumped into their parent's slot), each contributing only its own
        # remaining_hours - total_remaining_hours is not used here to avoid double-counting
        # a sub-task's hours both at its own position and at its parent's.
        today = fields.Date.context_today(self)
        for project in self.mapped('project_id'):
            all_tasks = project.task_ids
            if not project.hours_forecast_enabled:
                all_tasks.predicted_start_date_own = False
                all_tasks.predicted_end_date_own = False
                continue

            excluded_tasks = all_tasks.filtered(lambda t: t.stage_id and not t.stage_id.include_in_hours_forecast)
            excluded_tasks.predicted_start_date_own = False
            excluded_tasks.predicted_end_date_own = False

            capacity = project.weekly_hours_capacity
            included_tasks = all_tasks - excluded_tasks
            # Queue starts at the right-most stage and works its way left; within a stage,
            # still top to bottom (priority desc, sequence, deadline, id).
            ordered_tasks = included_tasks.sorted(
                key=lambda t: (
                    -t.stage_id.sequence, -int(t.priority), t.sequence, t.date_deadline or datetime.max, -t.id,
                )
            )
            # A task's predicted start is the previous task's predicted end (today for the
            # first one in the queue), so the Gantt chain is gap-free.
            cumulative_hours = 0.0
            for task in ordered_tasks:
                start_hours = cumulative_hours
                cumulative_hours += task.remaining_hours
                if capacity > 0:
                    task.predicted_start_date_own = today + timedelta(days=start_hours / capacity * 7)
                    task.predicted_end_date_own = today + timedelta(days=cumulative_hours / capacity * 7)
                else:
                    task.predicted_start_date_own = False
                    task.predicted_end_date_own = False

        unassigned = self.filtered(lambda t: not t.project_id)
        unassigned.predicted_start_date_own = False
        unassigned.predicted_end_date_own = False

    @api.depends(
        'predicted_start_date_own', 'child_ids.predicted_start_date',
        'predicted_end_date_own', 'child_ids.predicted_end_date',
    )
    def _compute_predicted_dates(self):
        for task in self.with_context(active_test=False):
            start_dates = [
                d for d in [task.predicted_start_date_own, *task.child_ids.mapped('predicted_start_date')] if d]
            end_dates = [
                d for d in [task.predicted_end_date_own, *task.child_ids.mapped('predicted_end_date')] if d]
            task.predicted_start_date = min(start_dates) if start_dates else False
            task.predicted_end_date = max(end_dates) if end_dates else False

    def write(self, vals):
        projects = self.env['project.project']
        if self._QUEUE_ORDER_FIELDS & set(vals):
            projects = self.mapped('project_id')
        result = super().write(vals)
        if projects:
            projects |= self.mapped('project_id')
            self._recompute_hours_forecast(projects)
        return result

    def _recompute_hours_forecast(self, projects):
        """Force the hours-forecast queue to be redone for every task of the given
        projects, bypassing Odoo's automatic dependency graph (see _QUEUE_ORDER_FIELDS).

        Runs as superuser, like Odoo's own recompute of stored fields: whoever may move a
        task isn't necessarily allowed to write on the project, its milestones or every
        other task in the queue."""
        projects = projects.sudo()
        tasks = projects.task_ids
        tasks._compute_predicted_dates_own()
        tasks._compute_predicted_dates()
        projects._compute_predicted_end_date()
        tasks.mapped('milestone_id')._compute_predicted_end_date()

    @api.model
    def _cron_recompute_hours_forecast(self):
        """predicted_start_date_own/predicted_end_date_own are anchored on today's date but,
        like weekly_hours_capacity_real, only recompute when something else changes (see
        write() above and weekly_hours_capacity_real's depends) - on a quiet day with no
        activity at all they'd otherwise keep showing yesterday's (or older) values. Run
        nightly so every project's forecast reflects the current date every morning."""
        projects = self.env['project.project'].search([])
        if not projects:
            return
        projects._compute_weekly_hours_capacity_real()
        self._recompute_hours_forecast(projects)
