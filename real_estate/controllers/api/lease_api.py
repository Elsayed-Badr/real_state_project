import json

import odoo
from odoo import http, fields
from odoo.http import request

from .common import TOKEN, check_api_key


class LeaseAPI(http.Controller):

    @http.route('/api/leases/<int:lease_id>', type='http', auth='none', methods=['GET'], csrf=False)
    def get_lease(self, lease_id):
        """
        GET http://localhost:8017/api/leases/
        """
        try:
            authorization_token = request.httprequest.headers.get('Authorization', '')
            if authorization_token != f'Bearer {TOKEN}':
                return request.make_json_response({'status': 'error', 'message': 'Unauthorized'}, status=401)
            lease = request.env['lease'].sudo().browse(lease_id)

            if not lease.exists():
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'lease not found'}),
                    headers={'Content-Type': 'application/json'}
                )
            data = {
                'status': 'success',
                'data': {
                    'id': lease.id,
                    'tenant_name': lease.tenant_id.name,
                    'property_name': lease.property_id.name,
                    'start_date': lease.start_date.isoformat() if lease.start_date else False,
                    'end_date': lease.end_date.isoformat() if lease.end_date else False,
                    'payments': [
                        {
                            'id': payment.id,
                            'name': payment.name,
                        }
                        for payment in lease.payment_ids
                    ],

                    'maintenance_requests': [
                        {
                            'id': maintenance.id,
                            'name': maintenance.name,
                        }
                        for maintenance in lease.maintenance_request_ids
                    ],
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

    @http.route('/api/leases', type='http', auth='none', methods=['GET'], csrf=False)
    def get_leases(self):
        """
        GET http://localhost:8017/api/leases
        """
        try:
            authorization_token = request.httprequest.headers.get('Authorization', '')
            if authorization_token != f'Bearer {TOKEN}':
                return request.make_json_response({'status': 'error', 'message': 'Unauthorized'}, status=401)
            leases = request.env['real_estate.lease'].sudo().search([])

            leases_dict = {}
            for lease in leases:
                payments = request.env['lease.payment'].sudo().search([('lease_id', '=', lease.id)])

                payments_dict = {}
                for payment in payments:
                    payments_dict[payment.name] = {
                        'id': payment.id,
                        'amount': payment.amount,
                        'due_date': payment.due_date.isoformat() if payment.due_date else None,
                        'payment_date': payment.payment_date.isoformat() if payment.payment_date else None,
                    }

                leases_dict[lease.name] = {
                    'id': lease.id,
                    'tenant_name': lease.tenant_id.name,
                    'payments': payments_dict,
                }

            data = {'status': 'success', 'data': leases_dict}
            return request.make_response(
                json.dumps(data),
                headers={'Content-Type': 'application/json'}
            )
        except Exception as e:
            return request.make_response(
                json.dumps({'status': 'error', 'message': str(e)}),
                headers={'Content-Type': 'application/json'}
            )

    @http.route('/api/tenants/<int:tenant_id>/leases', type='http', auth='none', methods=['GET'], csrf=False)
    @check_api_key
    def list_tenant_leases(self, tenant_id):
        tenant = request.env['real_estate.tenant'].browse(tenant_id).exists()
        if not tenant:
            return request.make_json_response(
                {'status': 'error', 'message': 'Tenant not found'}, status=404)

        leases = request.env['real_estate.lease'].search([('tenant_id', '=', tenant_id)])
        return request.make_json_response({
            'status': 'success',
            'data': [{
                'id': lease.id,
                'name': lease.name,
                'property': lease.property_id.name,
                'start_date': fields.Date.to_string(lease.start_date),
                'end_date': fields.Date.to_string(lease.end_date),
                'monthly_rent': lease.monthly_rent,
                'state': lease.state,
            } for lease in leases],
        })

    @http.route('/api/searche_leases', type='http', auth='none', methods=['POST'], csrf=False)
    def search_leases(self):
        if request.httprequest.headers.get('Authorization') != f'Bearer {TOKEN}':
            return request.make_json_response({'status': 'error', 'message': 'Unauthorized'}, status=401)

        try:
            body = request.get_json_data()
            start_date = fields.Date.to_date(body.get('start_date'))
            end_date = fields.Date.to_date(body.get('end_date'))
        except Exception as e:
            return request.make_json_response({'status': 'error', 'message': str(e)}, status=400)

        if not start_date or not end_date or end_date < start_date:
            return request.make_json_response(
                {'status': 'error', 'message': 'Send both dates, end_date not before start_date'}, status=400)

        leases = request.env['real_estate.lease'].sudo().search([
            ('start_date', '>=', start_date),
            ('end_date', '<=', end_date),
        ])
        return request.make_json_response({
            'status': 'success',
            'data': [{
                'id': lease.id,
                'name': lease.name,
                'start_date': fields.Date.to_string(lease.start_date),
                'end_date': fields.Date.to_string(lease.end_date),
            } for lease in leases],
        })

    @http.route('/api/markasrisk/<int:lease_id>', type='http', auth='none', methods=['POST'], csrf=False)
    def mark_lease_at_risk(self, lease_id):
        """
        POST http://localhost:8017/api/markasrisk/5
        """
        try:
            authorization_token = request.httprequest.headers.get('Authorization', '')
            if authorization_token != f'Bearer {TOKEN}':
                return request.make_json_response({'status': 'error', 'message': 'Unauthorized'}, status=401)
            request.update_env(user=odoo.SUPERUSER_ID)

            lease = request.env['real_estate.lease'].sudo().browse(lease_id)

            if not lease.exists():
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'Lease not found'}),
                    headers={'Content-Type': 'application/json'}
                )

            lease.mark_as_risk()

            return request.make_response(
                json.dumps({'status': 'success', 'message': f'{lease.name} is at risk'}),
                headers={'Content-Type': 'application/json'}
            )
        except Exception as e:
            return request.make_response(
                json.dumps({'status': 'error', 'message': str(e)}),
                headers={'Content-Type': 'application/json'}
            )