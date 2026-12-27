import json

from odoo import http
from odoo.http import request

from .common import TOKEN


class TenantAPI(http.Controller):

    @http.route('/api/tenant/<int:tenant_id>', type='http', auth='none', methods=['GET'], csrf=False)
    def get_tenant(self, tenant_id):
        """
        GET http://localhost:8017/api/tenant/6
        """
        try:
            tenant = request.env['real_estate.tenant'].sudo().browse(tenant_id)
            authorization_token = request.httprequest.headers.get('Authorization', '')
            print(authorization_token)
            if authorization_token != f'Bearer {TOKEN}':
                return request.make_json_response({'status': 'error', 'message': 'Unauthorized'}, status=401)
            if not tenant.exists():
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'Tenant not found'}),
                    headers={'Content-Type': 'application/json'}
                )
            data = {
                'status': 'success',
                'data': {
                    'id': tenant.id,
                    'name': tenant.name,
                    'email': tenant.email,
                    'phone': tenant.phone,
                    'city': tenant.city,
                    'date_joined': tenant.date_joined.isoformat() if tenant.date_joined else None,
                    'paid_amount': tenant.paid_amount,
                }
            }
            return request.make_response(
                json.dumps(data),
                headers={'Content-Type': 'application/json'}
            )
        except Exception as e:
            return request.make_response(
                json.dumps({'status': 'error', 'message': str(e)}),
                headers={'Content-Type': 'application/json'}
            )

    @http.route('/api/tenants', type='http', auth='none', methods=['GET'], csrf=False)
    def get_tenants(self):
        """ GET http://localhost:8017/api/tenants """
        try:
            authorization_token = request.httprequest.headers.get('Authorization', '')
            if authorization_token != f'Bearer {TOKEN}':
                return request.make_json_response({'status': 'error', 'message': 'Unauthorized'}, status=401)
            partners = request.env['res.partner'].sudo().search([('is_tenant', '=', True)])

            tenants = []
            for partner in partners:
                tenants.append({
                    'name': partner.name,
                })

            data = {
                'data': tenants,
            }
            return request.make_response(
                json.dumps(data),
                headers={'Content-Type': 'application/json'}
            )
        except Exception as e:
            return request.make_response(
                json.dumps({'status': 'error', 'message': str(e)}),
                headers={'Content-Type': 'application/json'}
            )

    @http.route('/api/tenantsearch/list', type='json', auth='user', methods=['POST'], csrf=False)
    def list_tenant(self, **kwargs):
        try:
            params = kwargs
            domain = []
            if params.get('phone'):
                domain.append(('phone', 'like', params['phone']))

            tenants = request.env['real_estate.tenant'].sudo().search(domain)
            data = []
            for tenant in tenants:
                data.append({
                    'id': tenant.id,
                    'name': tenant.name,
                    'phone': tenant.phone,
                })

            return {
                'status': 'success',
                'count': len(data),
                'data': data
            }
        except Exception as e:
            return {'status': 'error', 'message': str(e)}

    @http.route('/api/tenant/create', type='json', auth='user', methods=['POST'], csrf=False)
    def create_tenant(self, **kwargs):
        try:
            params = kwargs.get('params', kwargs)
            if not params.get('name') or not params.get('email') or not params.get('external_id'):
                return {
                    'status': 'error',
                    'message': 'Email and price and External ID are required'
                }
            tenant = request.env['real_estate.tenant'].create({  #.sudo()
                'name': params.get('name'),
                'email': params.get('email'),
                'date_of_birth': params.get('date_of_birth'),
                'external_id': params.get('external_id'),
            })
            return {
                'status': 'success',
                'message': 'tenant created successfully',
                'data': {
                    'tenant_id': tenant.id,
                    'name': tenant.name,
                    'external_id': tenant.external_id
                }
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }