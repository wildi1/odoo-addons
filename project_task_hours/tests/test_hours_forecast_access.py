from datetime import timedelta

from odoo import fields
from odoo.tests import TransactionCase, new_test_user, tagged


@tagged('post_install', '-at_install')
class TestHoursForecastAccess(TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.user = new_test_user(
            cls.env, login='hours_project_user', groups='base.group_user,project.group_project_user')
        cls.stage_todo, cls.stage_doing = cls.env['project.task.type'].create([
            {'name': 'To Do', 'sequence': 1},
            {'name': 'Doing', 'sequence': 2},
        ])
        cls.project = cls.env['project.project'].create({
            'name': 'Forecast',
            'privacy_visibility': 'employees',
            'weekly_hours_capacity': 7.0,  # one hour per day
            'type_ids': [(6, 0, (cls.stage_todo | cls.stage_doing).ids)],
        })
        cls.milestone = cls.env['project.milestone'].create({
            'name': 'Milestone', 'project_id': cls.project.id})
        cls.task_a, cls.task_b = cls.env['project.task'].create([
            {'name': name, 'project_id': cls.project.id, 'stage_id': cls.stage_todo.id,
             'allocated_hours': hours, 'sequence': sequence, 'milestone_id': cls.milestone.id}
            for name, hours, sequence in (('A', 2.0, 1), ('B', 3.0, 2))
        ])

    def test_project_user_moves_task(self):
        """A user who may edit tasks but not projects can move a task, and the whole
        queue, the milestone and the project are still updated."""
        self.assertFalse(self.project.with_user(self.user).has_access('write'))
        today = fields.Date.context_today(self.project)
        self.assertEqual(self.task_b.predicted_start_date, today + timedelta(days=2))

        self.task_b.with_user(self.user).write({'stage_id': self.stage_doing.id})
        self.env.flush_all()
        self.env.invalidate_all()

        self.assertEqual(self.task_b.predicted_start_date, today)
        self.assertEqual(self.task_b.predicted_end_date, today + timedelta(days=3))
        self.assertEqual(self.task_a.predicted_start_date, today + timedelta(days=3))
        self.assertEqual(self.task_a.predicted_end_date, today + timedelta(days=5))
        self.assertEqual(self.milestone.predicted_end_date, today + timedelta(days=5))
        self.assertEqual(self.project.predicted_end_date, today + timedelta(days=5))
