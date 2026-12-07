from odoo import models, fields, api

class Property(models.Model):
    _name = 'real_estate.property'
    _description = 'Real Estate Property'

    name = fields.Char(string='Property Name', required=True, index=True)
    description = fields.Text(string='Description')
    price = fields.Float(string='Monthly Rent', required=True)    
    bedrooms = fields.Integer(string='Bedrooms', required=True)
    available = fields.Boolean(string='Available', default=True, index=True) 
    square_feet = fields.Float(string="Square Feet")
    agent_id = fields.Many2one("res.users", string="Agent")

    property_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa', 'Villa'),
        ('commercial', 'Commercial'),
    ], string='Property Type', required=False)

    def mark_as_available(self):
        """Mark property as available"""
        for record in self:
            record.write({'available': True,'description':'Type of property is: ' + record.property_type})
    def mark_as_unavailable(self):
        """Mark property as available"""
        for record in self:
            record.write({'available': False, 'description':'unavailable'})

    def get_available_property(self):
        available_property =  self.search([('available', '=', True)])      
        print("Available Properties:", available_property.mapped('name'))  

        for record in self:
            record.write({'description': available_property.mapped('name') })