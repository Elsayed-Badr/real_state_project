from odoo import models, fields, api


class LeaseBulkWizard(models.TransientModel):
    _name = 'lease.bulk.wizard'
    _description = 'Bulk Change Lease Status'

    lease_ids = fields.Many2many(
        'real_estate.lease',
        'lease_bulk_wizard_rel',
        'wizard_id',
        'lease_id',
        string='Leases',
    )
    new_state = fields.Selection([
        ('draft', 'Draft'),
        ('active', 'Active'),
        ('at_risk', 'At Risk'),
        ('expired', 'Expired'),
        ('cancelled', 'Cancelled'),
    ], string='New Status', required=True)

    def action_change_state(self):
        self.ensure_one()
        if not self.lease_ids:
            return {'type': 'ir.actions.act_window_close'}

        self.lease_ids.write({'state': self.new_state})

        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': 'Status Changed',
                'message': f'{len(self.lease_ids)} leases changed to {self.new_state}.',
                'type': 'success',
                'next': {'type': 'ir.actions.act_window_close'},
            },
        }