from odoo import models, fields, api
from odoo.exceptions import UserError


class PaymentWizard(models.TransientModel):
    _name = 'payment.wizard'
    _description = 'Register Payment Wizard'

    lease_id = fields.Many2one(
        'real_estate.lease',
        string='Lease',
        required=True,
        readonly=True
    )

    property_id = fields.Many2one(
        'real_estate.property',
        string='Property',
        related='lease_id.property_id',
        readonly=True
    )

    amount = fields.Float(
        string='Amount',
        required=True
    )

    due_date = fields.Date(
        string='Due Date',
        required=True,
        default=fields.Date.today
    )

    payment_date = fields.Date(
        string='Payment Date',
        default=fields.Date.today
    )

    payment_method_id = fields.Many2one(
        'lease.payment.method',
        string='Payment Method'
    )

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)

        lease_id = self.env.context.get('default_lease_id')

        if lease_id:
            lease = self.env['real_estate.lease'].browse(lease_id)

            if lease.state != 'active':
                raise UserError(
                    'You can only register payment for active leases.'
                )

            res['amount'] = lease.monthly_rent

        return res

    def action_submit_payment(self):
        self.ensure_one()

        if self.lease_id.state != 'active':
            raise UserError(
                'You can only register payment for active leases.'
            )

        if self.amount <= 0:
            raise UserError('Amount must be greater than zero.')

        self.env['lease.payment'].create({
            'lease_id': self.lease_id.id,
            'amount': self.amount,
            'due_date': self.due_date,
            'payment_date': self.payment_date,
            'payment_method_id': self.payment_method_id.id,
        })

        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Success',
                'message': 'Payment Registered Successfully!',
                'type': 'success',
                'sticky': False,
                'next': {
                    'type': 'ir.actions.act_window_close'
                }
            }
        }
