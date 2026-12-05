from odoo import models, fields, api

class Lease(models.Model):
    _name = 'real_estate.lease'
    _description = 'Property Lease Agreement'

    name = fields.Char(string='Lease Reference', required=True, copy=False , default='New')
    property_id = fields.Many2one(
        'real_estate.property',
        string='Property',
        required=True,
        ondelete='cascade',  # If property deleted, delete lease too
        index=True
    )
    tenant_id = fields.Many2one(
        'real_estate.tenant',
        string='Tenant',
        required=True,
        ondelete='cascade',
        index=True
    )
    
    start_date = fields.Date(string='Start Date', required=True)
    end_date = fields.Date(string='End Date', required=True)
    monthly_rent = fields.Float(string='Monthly Rent', required=True)
    deposit_paid = fields.Float(string='Deposit Paid')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
         if vals.get('name', 'New') == 'New':
            vals['name'] = self.env['ir.sequence'].next_by_code('real_estate.lease') or 'New'
        return super().create(vals_list)
