import json

from odoo import http
from odoo.http import request

from .common import TOKEN


class PaymentAPI(http.Controller):

    @http.route('/api/payment/<int:payment_id>', type='http', auth='none', methods=['GET'], csrf=False)
    def get_payment(self, payment_id):
        """
        GET http://localhost:8017/api/payment/19
        """
        try:
            authorization_token = request.httprequest.headers.get('Authorization', '')
            if authorization_token != f'Bearer {TOKEN}':
                return request.make_json_response({'status': 'error', 'message': 'Unauthorized'}, status=401)
            payment = request.env['lease.payment'].sudo().browse(payment_id)

            if not payment.exists():
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'Payment not found'}),
                    headers={'Content-Type': 'application/json'}
                )
            data = {
                'status': 'success',
                'data': {
                    'id': payment.id,
                    'name': payment.name,
                    'tenant_name': payment.lease_id.tenant_id.name,
                    'amount': payment.amount,
                    'due_date': payment.due_date.isoformat() if payment.due_date else None,
                    'payment_date': payment.payment_date.isoformat() if payment.payment_date else None,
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

    @http.route('/api/createleasepayment/create', type='json', auth='public', methods=['POST'], csrf=False)
    def create_payment(self, **kwargs):
        try:
            params = kwargs.get('params', kwargs)
            if not params.get('lease_id') or not params.get('amount') or not params.get('due_date'):
                return {
                    'status': 'error',
                    'message': 'lease_id, amount and due_date are required'
                }

            lease = request.env['real_estate.lease'].sudo().browse(params.get('lease_id'))
            if not lease.exists():
                return {'status': 'error', 'message': 'Lease not found'}

            request.env['lease.payment'].sudo().create({
                'lease_id': lease.id,
                'amount': params.get('amount'),
                'due_date': params.get('due_date'),
            })
            return {
                'status': 'success',
                'message': 'Payment created successfully',
            }
        except Exception as e:
            return {'status': 'error', 'message': str(e)}