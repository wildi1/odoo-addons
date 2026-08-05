from odoo import models


class ProjectTask(models.Model):
    _inherit = 'project.task'

    def _get_message_thread_task_ids(self):
        """Ids of this task and all its sub-tasks (any depth), limited to what the
        current user can actually read, for use as an extended chatter message domain."""
        self.ensure_one()
        return self.search([('id', 'child_of', self.id)]).ids
