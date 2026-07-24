from odoo import fields, models


class MailNotification(models.Model):
    _inherit = 'mail.notification'

    message_date = fields.Datetime(related='mail_message_id.date', string='Date')
    message_subject = fields.Char(related='mail_message_id.subject', string='Subject')
    message_email_from = fields.Char(related='mail_message_id.email_from', string='From')
    message_preview = fields.Char(related='mail_message_id.preview', string='Preview')
    message_body = fields.Html(related='mail_message_id.body', string='Body')

    def action_open_document(self):
        self.ensure_one()
        return self.mail_message_id.action_open_document()
