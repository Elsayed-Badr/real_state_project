from odoo import models, fields, api
from odoo.exceptions import ValidationError, UserError, AccessError

class RealStatePaymentMethod(models.Model):
    _name = 'lease.payment.method'
    _description = 'Lease Payment Method'

    name = fields.Char(
        string='Payment Method',
        required=True
    )


class LeasePayment(models.Model):
    _name = 'lease.payment'
    _description = 'Lease Payment'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'due_date desc, id desc'

    name = fields.Char(
        string='Payment Reference',
        required=True,
        readonly=True,
        default='New'
    )

    lease_id = fields.Many2one(
        'real_estate.lease',
        string='Lease',
        required=True,
        ondelete='cascade',
        tracking=True
    )

    

    due_date = fields.Date(
        string='Due Date',
        required=True,
        tracking=True
    )

    amount = fields.Float(
        string='Amount Due',
        required=True,
        tracking=True
    )

    payment_date = fields.Date(
        string='Payment Date',
        tracking=True
    )

    payment_method_id = fields.Many2one(
        'lease.payment.method',
        string='Payment Method'
    )

    @models.api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code(
                    'lease.payment'
                ) or 'New'

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('lease.payment') or 'New'

        return super().create(vals_list)


    @api.constrains('payment_method_id', 'lease_id')
    def _check_dates(self):
        """Ensure end date is after start date"""
        for record in self:
            tenant = record.lease_id.tenant_id
            if record.payment_method_id and tenant.prefred_payment_method:
                if tenant.prefred_payment_method.id != record.payment_method_id.id:
                    raise ValidationError(f"The preferred payment method for {tenant.name} is {tenant.prefred_payment_method.name}.")

