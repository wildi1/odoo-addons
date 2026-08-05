from odoo import http
from odoo.http import request

from odoo.addons.mail.controllers.thread import ThreadController
from odoo.addons.mail.tools.discuss import Store


class ProjectMessagingExtendedThreadController(ThreadController):

    @http.route()
    def mail_thread_messages(self, thread_model, thread_id, fetch_params=None, include_subtasks=None):
        if thread_model != 'project.task' or not include_subtasks:
            return super().mail_thread_messages(thread_model, thread_id, fetch_params=fetch_params)

        thread = self._get_thread_with_access(thread_model, thread_id, mode='read')
        if not thread:
            return super().mail_thread_messages(thread_model, thread_id, fetch_params=fetch_params)

        domain = [
            ('res_id', 'in', thread._get_message_thread_task_ids()),
            ('model', '=', 'project.task'),
            ('message_type', '!=', 'user_notification'),
        ]
        res = request.env['mail.message']._message_fetch(domain, **(fetch_params or {}))
        messages = res.pop('messages')
        if not request.env.user._is_public():
            messages.set_message_done()
        return {
            **res,
            'data': Store().add(messages).get_result(),
            'messages': messages.ids,
        }
