from odoo import models, fields, api
from datetime import date
from odoo.exceptions import ValidationError, UserError, AccessError

class Tenant(models.Model):
    _name = 'real_estate.tenant'
    _description = 'Real Estate Tenant'
    _order = 'name asc'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    property_type = fields.Selection([
    ('apartment', 'Apartment'),
    ('house', 'House'),
    ('villa', 'Villa'),
    ('commercial', 'Commercial'),
], string='Property Type', tracking=True)
    
    # === CORE FIELDS ===
    name = fields.Char(string='Tenant Name', required=True, index=True, tracking=True)
    email = fields.Char(string='Email', required=True, index=True, tracking=True)
    phone = fields.Char(string='Phone Number', tracking=True)
    mobile = fields.Char(string='Mobile Number', tracking=True) 
    city = fields.Char(string='City', tracking=True)
    date_joined = fields.Date(string='Date Joined', default=fields.Date.today, readonly=True, tracking=True)
    date_of_birth = fields.Date(string='Date of Birth', tracking=True)
    age = fields.Integer(string = 'Age', readonly=True, tracking=True)
    notes = fields.Text(string='Notes', tracking=True)
    active = fields.Boolean(string='Active', default=True, tracking=True)
    

    def get_tenant_name(self):
        if not self.env.user.has_group('real_estate.group_tenant_manager'):
            raise AccessError("Only Tenant Managers can mark properties as available.")
        for record in self:
            if record.active:
                record.write({'notes': "Is Active"})
            else:
                record.write({'notes': record.name})

############################################################################
    lease_ids = fields.One2many('real_estate.lease', 'tenant_id', string='Leases')    
    
    paid_amount = fields.Float(
        string="Paid Amount",
        compute='_compute_paid_amount'
    )


    @api.depends('lease_ids.state', 'lease_ids.monthly_rent')
    def _compute_paid_amount(self):
        for record in self:
            active_leases = record.lease_ids.filtered(lambda l: l.state == 'active')
            record.paid_amount = sum(active_leases.mapped('monthly_rent'))

    @api.onchange('property_type')
    def _onchange_property_type(self):
        for record in self:
            if record.property_type:
                record.notes = 'property type is "%s"' % record.property_type
            else:
                record.notes = False

##########################################################################3
    @api.model_create_multi
    def create(self, vals_list):

        for vals in vals_list:
            if not vals.get('email'):
                raise ValidationError("Email cannot be empty!")

        records = super().create(vals_list)

        for record in records:
            if record.date_of_birth:
                record.age = date.today().year - record.date_of_birth.year
        return records


    def write(self, vals):
        result = super().write(vals)

        if 'date_of_birth' in vals:
            for record in self:
                if record.date_of_birth:
                    record.age = date.today().year - record.date_of_birth.year
                else:
                    record.age = 0
        return result

    def copy(self, default=None):
        default = dict(default or {})

        for record in self:
            if record.property_type == 'villa':
                raise ValidationError("You cannot copy a Villa property!")

            default['notes'] = 'not villa'

        return super().copy(default)

    


# @api.model_create_multi
# def create(self, vals_list):
#     for vals in vals_list:
#         if vals.get('date_of_birth'):
#             dob = fields.Date.to_date(vals['date_of_birth'])
#             today = date.today()

#             vals['age'] = today.year - dob.year - (
#                 (today.month, today.day) < (dob.month, dob.day)
#             )

#     return super().create(vals_list)

# def write(self, vals):
#     if 'date_of_birth' in vals:
#         if vals['date_of_birth']:
#             dob = fields.Date.to_date(vals['date_of_birth'])
#             today = date.today()

#             vals['age'] = today.year - dob.year - (
#                 (today.month, today.day) < (dob.month, dob.day)
#             )
#         else:
#             vals['age'] = 0

#     return super().write(vals)


