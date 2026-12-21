from odoo import models, fields, api
from odoo.exceptions import ValidationError, UserError, AccessError
from datetime import timedelta,datetime,date

class TenantReportSummary(models.AbstractModel):
    _name = 'report.real_estate.report_tenant_summary'
    _description = 'Tenant Summary Report'

    @api.model
    def _get_report_values(self, docids, data=None):
        """
        Override to add custom data to report context
        """
        tenants = self.env['real_estate.tenant'].browse(docids)


        tenant_leases = {}

        for tenant in tenants:
            leases = self.env['real_estate.lease'].search([
                ('tenant_id', '=', tenant.id),
            ], order='start_date desc')
            tenant_leases[tenant.id] = leases

        return {
            'doc_ids': docids,
            'doc_model': 'real_estate.property',
            'docs': tenants,
            'tenant_leases': tenant_leases,
            'report_date': datetime.now(),
        }