# from odoo.exceptions import ValidationError
# from odoo.exceptions import UserError#
from odoo import models, fields

class ContactEdit(models.Model):
    _inherit = 'res.partner'

    property_type = fields.Selection([
        ('apartment', 'Apartment'),
        ('house', 'House'),
        ('villa', 'Villa'),
        ('commercial', 'Commercial'),
    ], string='Property Type', required=True) 
    is_tenant = fields.Boolean()    
    phone = fields.Char(required=True)

    def toggle_active(self):
        res = super().toggle_active() #متقدرش تعمل ارشيف و انت حاطط ContactEdit لوحدها جوا 
        for rec in self:
            rec.write({'comment': 'employee not avilabale'})
        
        return res  