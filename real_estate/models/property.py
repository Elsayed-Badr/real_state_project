from odoo import models, fields, api
from odoo.exceptions import ValidationError, UserError, AccessError

class Property(models.Model):
    _name = 'real_estate.property'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'Real Estate Property'

    name = fields.Char(string='Property Name', required=True, index=True)
    description = fields.Text(string='Description')
    postcode = fields.Char(string='Post Code')
    price = fields.Float(string='Monthly Rent', required=True)    
    bedrooms = fields.Integer(string='Bedrooms', required=True)
    available = fields.Boolean(string='Available', default=True, index=True) 
    square_feet = fields.Float(string="Square Feet")
    agent_id = fields.Many2one("res.users", string="Agent", default=lambda self: self.env.user)
    property_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa', 'Villa'),
        ('commercial', 'Commercial'),
    ], string='Property Type', required=False)
    
##############################################################################################################
    @api.onchange('monthly_rent')
    def _onchange_monthly_rent(self):
        """Set deposit as one month rent."""
        if self.monthly_rent and not self.deposit_paid:
            self.deposit_paid = self.monthly_rent

    lease_ids = fields.One2many('real_estate.lease', 'property_id', string='Leases')    
    
    monthly_revenue = fields.Float(
        string="Monthly Revenue",
        compute='_compute_monthly_revenue'
    )

    @api.depends('lease_ids.state', 'lease_ids.monthly_rent')
    def _compute_monthly_revenue(self):
        for record in self:
            # This filters and sums - reads related records
            active_leases = record.lease_ids.filtered(
                lambda l: l.state != 'expired' and l.state != 'cancelled'
            )
            record.monthly_revenue = sum(active_leases.mapped('monthly_rent'))
#############################################################################################

    def mark_as_available(self):
        """Mark property as available"""
        if not self.env.user.has_group('real_estate.group_property_manager'):
            raise AccessError("Only Property Managers can mark properties as available.")
        for record in self:
            record.write({'available': True,'description':'Type of property is: ' + record.property_type or ''})
    def mark_as_unavailable(self):
        """Mark property as available"""
        for record in self:
            record.write({'available': False, 'description':'unavailable'})

    def get_available_property(self):
        available_property =  self.search([('available', '=', True)])      
        print("Available Properties:", available_property.mapped('name'))  

        for record in self:
            record.write({'description': available_property.mapped('name') })

    def unlink(self):
        for record in self:
            if record.available:
                raise UserError("You cannot delete an active Prperty!")
        return super().unlink()

    def copy(self, default=None):
     default = dict(default or {})
     default.update({
         'name':self.name + '  (copy)',
         'available': False,
         'price':0.0,
     })
     default['price'] = 0.0
     return super().copy(default)

    def copy(self, default=None):
        default = dict(default or {})

        for record in self:
            if record.property_type == 'villa':
                raise UserError("You cannot copy a Villa property!")

            default['notes'] = 'not villa'
        return super().copy(default)


    