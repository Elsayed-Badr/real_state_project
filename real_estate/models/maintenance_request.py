from odoo import models, fields, api
from odoo.exceptions import ValidationError, UserError, AccessError
from datetime import timedelta


class MaintenanceRequest(models.Model):
    _name = 'real_estate.maintenance.request'
    _description = 'Property Maintenance Request'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    
    name = fields.Char()
    property_id = fields.Many2one(related='lease_id.property_id', store=True)
    lease_id = fields.Many2one('real_estate.lease',domain="[('state', '=', 'active')]",)
    tenant_id = fields.Many2one(related='lease_id.tenant_id', store=True)
    total_cost = fields.Float(compute='_compute_total_cost',string='Total Cost', store=True)
    
    issue_type = fields.Selection([
        ('plumbing', 'Plumbing'),
        ('electrical', 'Electrical'),
        ('air_condition', 'Air Condition'),
        ('appliance', 'Appliance'),
        ('other', 'Other')
    ], required=True)
    description = fields.Text(required=True, tracking=True)
    urgency = fields.Selection([
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('emergency', 'Emergency')
    ], default='medium', required=True)
    
    state = fields.Selection([
        ('draft', 'Draft'),
        ('submitted', 'Submitted'),
        ('assigned', 'Assigned'),
        ('in_progress', 'In Progress'),
        ('done', 'Completed'),
        ('cancelled', 'Cancelled')
    ], default='draft', tracking=True)
    
    assigned_to = fields.Many2one('res.users', string='Assigned To')
    scheduled_date = fields.Date()
    completion_date = fields.Date()
    actual_cost = fields.Float()
    total_cost = fields.Float(compute='_compute_total_cost', string='Total Cost')
    preferred_date = fields.Date(string='Preferred Maintenance Date')
    tenant_phone = fields.Char(string='Tenant Contact Phone')

    @api.depends('actual_cost')
    def _compute_total_cost(self):
        for rec in self:
            rec.total_cost = rec.actual_cost * 1.3

    # @api.onchange('scheduled_date')
    # def _onchange_scheduled_date(self):
    #     if self.scheduled_date and self.scheduled_date <= fields.Date.context_today(self):
    #         self.scheduled_date = False
    #         return ValidationError

    def _check_scheduled_date_vals(self, vals):
        scheduled = vals.get('scheduled_date')
        if scheduled:
            if fields.Date.to_date(scheduled) <= fields.Date.context_today(self):
                raise ValidationError("Scheduled date must be after today.")

    # def write(self, vals):
    #     self._check_scheduled_date_vals(vals)
    #     return super().write(vals)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            self._check_scheduled_date_vals(vals)
            if vals.get('name', 'New') == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code(
                    'real_estate.maintenance.request') or 'New'
        return super().create(vals_list)



    @api.model
    def _cron_auto_complete_task(self):
        today = fields.Date.today()
        tomorrow = today + timedelta(days=1)
        self.search([('state', '!=', 'done'), ('scheduled_date', '<', today)]).write({'state': 'done'})
        self.search([('state', '!=', 'done'), ('scheduled_date', '=', False)]).write({'scheduled_date': tomorrow})

    @api.model
    def _cron_send_tomorrow_requests(self):
        tomorrow = fields.Date.today() + timedelta(days=1)
        requests = self.search([
            ('assigned_to', '!=', False),
            ('scheduled_date', '=', tomorrow),
            ('state', '!=', 'done'),
        ])
        template = self.env.ref(
            'real_estate.email_template_maintenance_tomorrow', raise_if_not_found=False)
        if not template:
            return
        for user in requests.mapped('assigned_to'):
            if not user.email:
                continue
            user_requests = requests.filtered(lambda r: r.assigned_to == user)
            template.with_context(maintenance_requests=user_requests).send_mail(user.id)
            for req in user_requests:
                req.message_post(body="Email sent to %s" % user.name)