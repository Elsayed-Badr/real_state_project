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