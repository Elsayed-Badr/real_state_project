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
    email = fields.Char(string='Email',index=True,required=False, tracking=False)
    phone = fields.Char(string='Phone Number', tracking=True)
    mobile = fields.Char(string='Mobile Number', tracking=True) 
    city = fields.Char(string='City', tracking=True)
    date_joined = fields.Date(string='Date Joined', default=fields.Date.today, readonly=True, tracking=True)
    date_of_birth = fields.Date(string='Date of Birth', tracking=True)
    age = fields.Integer(string = 'Age', readonly=True,compute='_compute_age')
    notes = fields.Text(string='Notes', tracking=True)
    active = fields.Boolean(string='Active', default=True, tracking=True)
    image = fields.Image(string="Tenant Image")
    external_id = fields.Char(string="External Id")
    prefred_payment_method= fields.Many2one(
        'lease.payment.method',
        string='Preferred Payment Method'
    )
    created_from_api = fields.Boolean(string='Created From Mobile', readonly=True, copy=False)

############Sql Constraints [Validation]######################################################3
    _sql_constraints = [
    ('email_unique', 'UNIQUE(email)', 'Email must be unique! This email is already registered.'),
]
####################################################################################################3


    @api.depends('date_of_birth')
    def _compute_age(self):
        today = date.today()
        for record in self:
            dob = record.date_of_birth
            if dob:
                record.age = today.year - dob.year - (
                    (today.month, today.day) < (dob.month, dob.day)
                )
            else:
                record.age = 0

    @api.constrains('date_of_birth')
    def _check_age(self):
        for record in self:
            if record.date_of_birth and record.age < 20:
                raise ValidationError("Tenant age must be 20 years or older.")


    @api.constrains('mobile', 'phone')
    def _check_mobile(self):
        for record in self:
            if record.mobile and record.phone and record.mobile == record.phone:
                raise ValidationError("Mobile and phone number must be different.")
            
    def get_tenant_name(self):
        if not self.env.user.has_group('real_estate.group_tenant_manager'):
            raise AccessError("Only Tenant Managers can mark properties as available.")
        for record in self:
            if record.active:
                record.write({'notes': "Is Active"})
            else:
                record.write({'notes': record.name})

    def action_print_tenant_summary(self):
        self.ensure_one()
        return self.env.ref('real_estate.action_report_tenant_summary').report_action(self)

############################################################################
    lease_ids = fields.One2many('real_estate.lease', 'tenant_id', string='Leases')
    user_id = fields.Many2one('res.users', string='Related User', index=True)    
    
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

##############################SMART BOUTTON TASK############################################
    lease_count = fields.Integer(string='Leases', compute='_compute_lease_count')   

    @api.depends('lease_ids')
    def _compute_lease_count(self):
        for record in self:
            record.lease_count = len(record.lease_ids)
    
    def action_view_leases(self):
        self.ensure_one()
        leases = self.lease_ids
        action = self.env['ir.actions.actions']._for_xml_id('real_estate.action_lease')
        if len(leases) >1:
            action['domain'] = [('id','in',leases.ids)]
        elif len(leases) == 1:
            form_view = [(self.env.ref('real_estate.view_lease_form').id, 'form')]
            if 'views' in action:
                action['views'] = form_view + [(state,view) for state,view in action['views']if view != 'form']
            else:
                action['views'] = form_view
            action['res_id'] = leases.id
        else:
            action = {'type': 'ir.actions.act_window_close'}
        return action



##############################SMART BOUTTON TASK diffrent way############################################
# def action_view_leases(self):
#     self.ensure_one()
#     leases = self.lease_ids
#     action = {
#         'type': 'ir.actions.act_window',
#         'name': 'Leases',
#         'res_model': 'real_estate.lease',
#         'view_mode': 'tree,kanban,form',
#         'domain': [('id', 'in', leases.ids)],
#         'context': {'default_tenant_id': self.id},
#     }
#     if len(leases) == 1:
#         action['view_mode'] = 'form'
#         action['res_id'] = leases.id
#     return action




######################################################################################################33
    @api.model_create_multi
    # def create(self, vals_list):

    #     # for vals in vals_list:
    #     #     if not vals.get('email'):
    #     #         raise ValidationError("Email cannot be empty!")

    #     records = super().create(vals_list)

    #     for record in records:
    #         if record.date_of_birth:
    #             record.age = date.today().year - record.date_of_birth.year
    #     return records


    # def write(self, vals):
    #     result = super().write(vals)

    #     if 'date_of_birth' in vals:
    #         for record in self:
    #             if record.date_of_birth:
    #                 record.age = date.today().year - record.date_of_birth.year
    #             else:
    #                 record.age = 0
    #     return result

    def copy(self, default=None):
        default = dict(default or {})

        for record in self:
            if record.property_type == 'villa':
                raise ValidationError("You cannot copy a Villa property!")

            default['notes'] = 'not villa'

        return super().copy(default)

        

    def get_created_source(self):
        self.ensure_one()
        return 'Mobile App' if self.created_from_api else 'Internal System'
    

    def action_export_excel(self):
        return {
            'type': 'ir.actions.act_url',
            'url': f'/real_estate/tenant/excel_export/{self.id}',
            'target': 'self',
        }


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


