import odoo
from odoo import http, fields
from odoo.http import request
import json
import hmac
from functools import wraps


class RealEstateAPI(http.Controller):

    @http.route('/api/properties/<int:property_id>', type='http', auth='public', methods=['GET'], csrf=False)
    # @validate_token
    def get_property(self, property_id):
        """
        GET http://localhost:8017/api/properties/29
        """
        try:
            prop = request.env['real_estate.property'].sudo().browse(property_id)

            if not prop.exists():
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'Property not found'}),
                    headers={'Content-Type': 'application/json'}
                )
            data = {
                'status': 'success',
                'data': {
                    'id': prop.id,
                    'name': prop.name,
                    'description': prop.description,
                    'price': prop.price,
                    'state': prop.state if hasattr(prop, 'state') else ('available' if prop.available else 'rented')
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

    @http.route('/api/tenant/<int:tenant_id>', type='http', auth='public', methods=['GET'], csrf=False)
    def get_tenant(self, tenant_id):
        """
        GET http://localhost:8017/api/tenant/6
        """
        try:
            tenant = request.env['real_estate.tenant'].sudo().browse(tenant_id)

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

    @http.route('/api/leases/<int:lease_id>', type='http', auth='public', methods=['GET'], csrf=False)
    # @validate_token
    def get_lease(self, lease_id):
        """
        GET http://localhost:8017/api/leases/
        """
        try:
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

    @http.route('/api/leases', type='http', auth='public', methods=['GET'], csrf=False)
    def get_leases(self):
        """
        GET http://localhost:8017/api/leases
        """
        try:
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



























    @http.route('/api/payment/<int:payment_id>', type='http', auth='public', methods=['GET'], csrf=False)
    def get_payment(self, payment_id):
        """
        GET http://localhost:8017/api/payment/19
        """
        try:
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




    @http.route('/api/tenants', type='http', auth='public', methods=['GET'], csrf=False)
    def get_tenants(self):

        """ GET http://localhost:8017/api/tenants """
        try:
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