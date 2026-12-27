from odoo import models, fields, api
from odoo.exceptions import ValidationError, UserError, AccessError
from datetime import timedelta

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
    bathrooms = fields.Integer(string="Bathroom")
    created_date = fields.Date(string='Created Date', default=fields.Date.today, readonly=True)
    available_from = fields.Date(string='Available From')
    deposit_required = fields.Float(string='Security Deposit')
    currency_id = fields.Many2one('res.currency', string='Currency', default=lambda self: self.env.company.currency_id)
    external_id = fields.Char(string='External Id')
    image_1920 = fields.Image(string="Property Image", max_width=1920, max_height=1920)
    created_from_api = fields.Boolean(string='Created From Mobile', readonly=True,copy=False)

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
###############################SMART BOUTOUN TASK###############################################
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
################################TASK BUTON Diffrent way####################################
# def action_view_leases(self):
#     self.ensure_one()
#     leases = self.lease_ids
#     action = {
#         'type': 'ir.actions.act_window',
#         'name': 'Leases',
#         'res_model': 'real_estate.lease',
#         'view_mode': 'tree,kanban,form',
#         'domain': [('id', 'in', leases.ids)],
#         'context': {'default_property_id': self.id},
#     }
#     if len(leases) == 1:
#         action['view_mode'] = 'form'
#         action['res_id'] = leases.id
#     return action


###################################################################################################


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


    @api.model
    def _cron_auto_change_price(self):
        for prop in self.search([]):
            prop.write({'price': prop.price * 1.1})


    @api.constrains('price')
    def _check_price(self):
        """Ensure end date is after start date"""
        for record in self:
                if record.price <= 0:
                    raise ValidationError("Price should be more than zero")

    @api.constrains('bedrooms')
    def _check_bedrooms(self):
        """Ensure end date is after start date"""
        for record in self:
            if record.bedrooms :
                if record.bedrooms < 5:
                    raise ValidationError("bedrooms should be more than 5")



    @api.constrains('available_from')
    def _check_available_from(self):
        today = fields.Date.context_today(self)
        yesterday = today - timedelta(days=1)
        for rec in self:
            if rec.available_from in (today, yesterday):
                raise ValidationError(
                    "Available From cannot be today or yesterday."
                )

    def marke_avaliable (self):
        for rec in self:
            rec.available = True

    def action_print_property_summary(self):
        self.ensure_one()
        return self.env.ref('real_estate.action_report_property_summary').report_action(self)

        

    def get_created_source(self):
        self.ensure_one()
        return 'Mobile App' if self.created_from_api else 'Internal System'


    def action_export_excel(self):
        return {
            'type': 'ir.actions.act_url',
            'url': f'/real_estate/property/excel_export/{self.id}',
            'target': 'self',
        }
