"""Website enquiries can be qualified and converted into event bookings."""
from odoo import api, fields, models


class CrmLead(models.Model):
    _inherit = 'crm.lead'

    kem_booking_id = fields.Many2one('kem.event.booking', 'Event Medical Booking',
                                     ondelete='set null', readonly=True, copy=False)

    def _kem_notify_new_enquiry(self, description='New enquiry received.'):
        """Bell notification + To Do activity for the assigned user."""
        self.ensure_one()
        user = self.user_id or self.env.ref('base.user_admin', raise_if_not_found=False)
        if not user:
            return True
        todo = self.env.ref('mail.mail_activity_data_todo', raise_if_not_found=False)
        if todo:
            self.env['mail.activity'].sudo().create({
                'activity_type_id': todo.id,
                'summary': 'New enquiry: %s' % self.name,
                'note': '<p>%s</p>' % description,
                'res_model_id': self.env['ir.model'].sudo()._get('crm.lead').id,
                'res_id': self.id,
                'user_id': user.id,
            })
        self.sudo().message_post(
            body='<p>%s Assigned to %s.</p>' % (description, user.name),
            partner_ids=[user.partner_id.id],
            message_type='notification',
            subtype_xmlid='mail.mt_comment',
        )
        return True

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        if self.env.context.get('kem_skip_enquiry_notify'):
            return records
        email_source = self.env.ref(
            'kem_event_medical.utm_source_email_enquiry', raise_if_not_found=False)
        if email_source:
            for record in records:
                if record.source_id == email_source:
                    record._kem_notify_new_enquiry('New email enquiry received.')
        return records

    def action_create_kem_booking(self):
        """Server action used from the Website Enquiries list (lead mining)."""
        for lead in self:
            if lead.kem_booking_id:
                continue
            booking = self.env['kem.event.booking'].create({
                'name': lead.name,
                'partner_id': lead.partner_id.id,
                'opportunity_id': lead.id,
                'event_type': 'other',
                'requirement': lead.description,
                'state': 'enquiry',
                'company_id': lead.company_id.id if 'company_id' in lead._fields else self.env.company.id,
                'notes': 'Created from a CRM opportunity.',
            })
            lead.kem_booking_id = booking.id
        return True

    def action_view_kem_booking(self):
        self.ensure_one()
        if not self.kem_booking_id:
            return {'type': 'ir.actions.act_window_close'}
        return {
            'type': 'ir.actions.act_window',
            'name': self.kem_booking_id.name,
            'res_model': 'kem.event.booking',
            'res_id': self.kem_booking_id.id,
            'view_mode': 'form',
        }
