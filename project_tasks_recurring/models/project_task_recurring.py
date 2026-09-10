from dateutil.relativedelta import relativedelta

from odoo import Command, api, fields, models


class ProjectTaskRecurring(models.Model):
    _name = 'project.task.recurring'
    _description = 'Recurring Task Template'

    name = fields.Char(string='Title', required=True, help="Title given to every task created from this template.")
    description = fields.Html(string='Description')
    project_id = fields.Many2one('project.project', string='Project', required=True)
    stage_id = fields.Many2one(
        'project.task.type', string='Target Stage',
        domain="[('project_ids', '=', project_id)]",
        help="Stage the created task is placed in. Left empty, the task falls back to the "
             "project's default stage.")
    tag_ids = fields.Many2many('project.tags', string='Tags')
    partner_id = fields.Many2one('res.partner', string='Customer')

    interval_number = fields.Integer(string='Repeat Every', default=1, required=True)
    interval_type = fields.Selection([
        ('days', 'Days'),
        ('weeks', 'Weeks'),
        ('months', 'Months'),
    ], string='Interval Unit', default='weeks', required=True)

    last_created_date = fields.Date(
        string='Last Created',
        help="Date the last task was created from this template. Empty if no task has been "
             "created yet.")
    next_created_date = fields.Date(
        compute='_compute_next_created_date', store=True, string='Next Creation',
        help="Date the next task is due to be created. Today's date until a first task has "
             "been created, then last_created_date shifted by the repeat interval.")

    task_ids = fields.One2many('project.task', 'recurring_task_id', string='Created Tasks')
    task_count = fields.Integer(compute='_compute_task_count', string='Tasks Created')
    active = fields.Boolean(default=True)

    @api.depends('last_created_date', 'interval_number', 'interval_type')
    def _compute_next_created_date(self):
        for recurring in self:
            if not recurring.last_created_date:
                recurring.next_created_date = fields.Date.context_today(recurring)
            else:
                recurring.next_created_date = recurring.last_created_date + recurring._get_interval_delta()

    @api.depends('task_ids')
    def _compute_task_count(self):
        for recurring in self:
            recurring.task_count = len(recurring.task_ids)

    def action_view_tasks(self):
        self.ensure_one()
        action = self.env['ir.actions.actions']._for_xml_id('project.action_view_task')
        action['domain'] = [('recurring_task_id', '=', self.id)]
        action['context'] = {}
        return action

    def _get_interval_delta(self):
        self.ensure_one()
        return relativedelta(**{self.interval_type: self.interval_number})

    def _create_task(self):
        self.ensure_one()
        task = self.env['project.task'].create({
            'name': self.name,
            'description': self.description,
            'project_id': self.project_id.id,
            'stage_id': self.stage_id.id,
            'tag_ids': [Command.set(self.tag_ids.ids)],
            'partner_id': self.partner_id.id,
            'recurring_task_id': self.id,
        })
        self.last_created_date = self.next_created_date
        return task

    @api.model
    def _cron_create_recurring_tasks(self):
        today = fields.Date.context_today(self)
        recurrings = self.search([('next_created_date', '<=', today)])
        for recurring in recurrings:
            recurring._create_task()
