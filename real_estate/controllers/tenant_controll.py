from odoo import http
from odoo.http import request


class TenantController(http.Controller):

    @http.route('/tenants', type='http', auth='public', website=True)
    def tenant_listing(self, **kw):
        tenants = request.env['real_estate.tenant'].sudo().search(
            [], order='create_date desc', limit=20)
        return request.render('real_estate.tenant_listing_page', {
            'tenants': tenants,
        })

    @http.route('/tenant/<int:tenant_id>', type='http', auth='user', website=True)
    def tenant_detail(self, tenant_id, **kw):
        tenant = request.env['real_estate.tenant'].browse(tenant_id)
        if not tenant.exists():
            return request.redirect('/tenants')
        return request.render('real_estate.tenant_detail_page', {
            'tenant': tenant,
        })

    @http.route('/tenant/<int:tenant_id>/viewing_request', type='http',
                auth='user', methods=['POST'], website=True)
    def tenant_viewing_request(self, tenant_id, **kw):
        tenant = request.env['real_estate.tenant'].sudo().browse(tenant_id)
        if not tenant.exists():
            return request.redirect('/tenants')
        template = request.env.ref(
            'real_estate.email_template_viewing_request',
            raise_if_not_found=False)
        if template:
            template.sudo().send_mail(tenant.id, force_send=True)
        return request.redirect('/tenant/%s' % tenant.id)