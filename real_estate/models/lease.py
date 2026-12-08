from odoo import models, fields, api
# from odoo.exceptions import UserError


class Lease(models.Model):
    _name = 'real_estate.lease'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'Property Lease Agreement'

    name = fields.Char(string='Lease Reference', required=True, copy=False , default='New')
    property_id = fields.Many2one(
        'real_estate.property',
        string='Property',
        required=True,
        ondelete='cascade',  # If property deleted, delete lease too
        index=True,
        tracking=True
    )
    tenant_id = fields.Many2one(
        'real_estate.tenant',
        string='Tenant',
        required=True,
        ondelete='cascade',
        index=True,
        tracking=True
    )

    state = fields.Selection([
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('at_risk', 'At Risk'),
        ('expired', 'Expired'),
        ('cancelled', 'Cancelled'),
    ], string='Status', default='draft', required=True)


   
    start_date = fields.Date(string='Start Date', readonly=True)
    end_date = fields.Date(string='End Date', required=True)
    monthly_rent = fields.Float(string='Monthly Rent', required=True)
    deposit_paid = fields.Float(string='Deposit Paid')
    notes = fields.Text(string='Notes')

    @api.model
    def create(self, vals):
        """Override create to generate lease reference"""
        today = fields.Date.today()
        monthly = self.env['real_estate.property'].browse(vals.get('property_id')).price
        if self.env.user.has_group('real_estate.group_tenant_manager'):
         deposit = monthly * 0.2
        elif self.env.user.has_group('real_estate.group_tenant'):
         deposit = monthly * 0.1
        property_name = self.env['real_estate.property'].browse(vals.get('property_id')).name
        tenant_name = self.env['real_estate.tenant'].browse(vals.get('tenant_id')).name
        vals['name'] = self.env['ir.sequence'].next_by_code('real_estate.lease')
        vals['monthly_rent'] = monthly
        vals['start_date'] = today
        vals['deposit_paid'] = deposit
        vals['notes'] = f"{property_name} | {tenant_name}"
        return super(Lease, self).create(vals)
        
        # if vals.get("monthly_rent",0) <= 0 :
        #     raise UserWarning("Monthly Rent must be Greater than Zero")
        # vals['deposit_paid'] = vals['monthly_rent'] * 0.1

        return super().create(vals_list)

    
    def mark_as_draft(self):
        """Mark Lease as Draft"""
        for record in self:
            record.state='draft'    
    
    def mark_as_active(self):
        """Mark lease as available"""
        for record in self:
            record.state='active'
    
    def mark_as_risk(self):
        """Mark property as available"""
        for record in self:
            record.state='at_risk'

    def mark_as_expired(self):
        """Mark Lease as Expired"""
        for record in self:
            record.state='expired'

    def mark_as_cancelled(self):
        """Mark Lease as Cancelled"""
        for record in self:
            record.state='cancelled'

    def get_tenant_name(self):
        for record in self:
            record.write({'notes': record.tenant_id.name})

    #################################################

    def unlink(self):
        for record in self:
            if record.state == 'active':
             raise UserWarning("You cannot delete an active lease!")

        return super().unlink()

    def copy(self, default=None):
        default = dict(default or {})
        default.update({
            'state': 'draft',
            'start_date': False,
        })

        return super().copy(default)
