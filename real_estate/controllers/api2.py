import odoo
from odoo import http, fields
from odoo.http import request
import json 
import hmac
from functools import wraps
from datetime import date, timedelta,datetime
from functools import wraps
TOKEN = "18cb047b5d3a06c7d3b8024bbe0faac5cf10b69a"

def check_api_key(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        header = request.httprequest.headers.get('Authorization', '')
        token = header[7:] if header.startswith('Bearer ') else ''
        uid = token and request.env['res.users.apikeys']._check_credentials(scope='rpc', key=token)
        if not uid:
            return request.make_json_response(
                {'status': 'error', 'message': 'Unauthorized'}, status=401)
        request.update_env(user=uid)  
        return func(*args, **kwargs)
    return wrapper

class RealEstateAPI(http.Controller):

    @http.route('/api/properties/<int:property_id>', type='http', auth='none', methods=['GET'], csrf=False)
    # @validate_token
    def get_property(self, property_id):
        """
        GET http://localhost:8017/api/properties/29
        """
        try:
            today = datetime.today().weekday()
            if today == 2:  # 2 = Wednesday
                return request.make_response(
                    json.dumps({'status': 'holiday', 'message': 'تعالى نورنا بكره '}, ensure_ascii=False),
                    headers={'Content-Type': 'application/json; charset=utf-8'}
                )
            authorization_token = request.httprequest.headers.get('Authorization', '')
            print(authorization_token)
            if authorization_token != f'Bearer {TOKEN}':
                return request.make_json_response({'status': 'error', 'message': 'Unauthorized'}, status=401)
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

    @http.route('/api/leases/<int:lease_id>', type='http', auth='none', methods=['GET'], csrf=False)
    # @validate_token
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

 
    #  """POST API For Property"""
    
    @http.route('/api/properties/create', type='json', auth='user', methods=['POST'], csrf=False)
    def create_property(self, **kwargs):
        try:
            params = kwargs.get('params', kwargs)
            if not params.get('name') or not params.get('price') or not params.get('external_id'):
                return {
                    'status': 'error',
                    'message': 'Name and price and External ID are required'
                }
            property_obj = request.env['real_estate.property'].sudo().create({
                'name': params.get('name'),
                'price': params.get('price'),
                'bedrooms': params.get('bedrooms', 5),
                'property_type': params.get('property_type', 'house'),
                'external_id': params.get('external_id'),
                'created_from_api': True,
            })
            return {
                'status': 'success',
                'message': 'Property created successfully',
                'data': {
                    'property_id': property_obj.id,
                    'name': property_obj.name,
                    'external_id': property_obj.external_id
                }
            }
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }

    #  """POST API For Tenant"""
    
    @http.route('/api/tenant/create', type='json', auth='user', methods=['POST'], csrf=False)
    def create_tenant(self, **kwargs):
        try:
            params = kwargs.get('params', kwargs)
            if not params.get('name') or not params.get('email') or not params.get('external_id'):
                return {
                    'status': 'error',
                    'message': 'Email and price and External ID are required'
                }
            tenant = request.env['real_estate.tenant'].create({ #.sudo()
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

    @http.route('/api/markasavialable/<int:property_id>', type='http', auth='none', methods=['POST'], csrf=False)
    def mark_property_available(self, property_id):
        """
        POST http://localhost:8017/api/markasavialable/29
        """
        try:
            authorization_token = request.httprequest.headers.get('Authorization', '')
            if authorization_token != f'Bearer {TOKEN}':
                return request.make_json_response({'status': 'error', 'message': 'Unauthorized'}, status=401)
            request.update_env(user=odoo.SUPERUSER_ID)
            today = datetime.today().weekday()
            if today == 1:  # 1 = Tuesday
                return request.make_response(
                    json.dumps({'status': 'holiday', 'message': 'تعالى نورنا بكره '}, ensure_ascii=False),
                    headers={'Content-Type': 'application/json; charset=utf-8'}
                )

            prop = request.env['real_estate.property'].sudo().browse(property_id)

            if not prop.exists():
                return request.make_response(
                    json.dumps({'status': 'error', 'message': 'Property not found'}),
                    headers={'Content-Type': 'application/json'}
                )

            prop.marke_avaliable()   

            data = {                
                'status': 'success',
                'message': f'{prop.name} is avaliable',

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

            payment = request.env['lease.payment'].sudo().create({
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

    @http.route('/api/properties/list', type='json', auth='public', methods=['POST'], csrf=False)
    def list_properties(self, **kwargs):
        try:
            params = kwargs
            domain = []
            if params.get('min_price'):
                domain.append(('price', '>=', params['min_price']))
            if params.get('max_price'):
                domain.append(('price', '<=', params['max_price']))
            if params.get('property_type'):
                domain.append(('property_type', '=', params['property_type']))
            
            properties = request.env['real_estate.property'].sudo().search(
                domain, 
            )
            data = []
            for prop in properties:
                data.append({
                    'id': prop.id,
                    'name': prop.name,
                    'price': prop.price,
                    'bedrooms': prop.bedrooms,
                    'property_type': prop.property_type,
                    'available': prop.available,
                })
            
            return {
                'status': 'success',
                'count': len(data),
                'data': data
            }
            
        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }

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

    @http.route('/api/login', type='json', auth='public', methods=['POST'], csrf=False)
    def login(self, **kwargs):
        try:
            params = kwargs.get('params', kwargs) if kwargs else {}
            db = params.get('db') or request.db
            login = params.get('login')
            password = params.get('password')

            if not db or not login or password is None:
                return {
                    'status': 'error',
                    'message': 'db, login and password are required'
                }

            request.session.authenticate(db, login, password)
            if request.session.uid is None:
                return {
                    'status': 'error',
                    'message': 'Authentication failed'
                }
            print("request.session.uid:", request.session.uid)
            request.session.db = db
            registry = odoo.modules.registry.Registry(db)
            with registry.cursor() as cr:
                return {
                    'status': 'success',
                    'session_id': request.session.sid
                }

        except Exception as e:
            return {
                'status': 'error',
                'message': str(e)
            }

    # @http.route('/api/tenants/<int:tenant_id>/leases', type='http', auth='none', methods=['GET'], csrf=False)
    # def list_tenant_leases(self, tenant_id):
    #     authorization_token = request.httprequest.headers.get('Authorization', '')
    #     print(authorization_token)
    #     if authorization_token != f'Bearer {TOKEN}':
    #         return request.make_json_response({'status': 'error', 'message': 'Unauthorized'}, status=401)

    #     tenant = request.env['real_estate.tenant'].sudo().browse(tenant_id).exists()
    #     if not tenant:
    #         return request.make_json_response({
    #             'status': 'error', 
    #             'message': 'Tenant not found'}, 
    #             status=404)

    #     leases = request.env['real_estate.lease'].sudo().search([('tenant_id', '=', tenant_id)])
    #     return request.make_json_response({
    #         'status': 'success',
    #         'data': [{
    #             'id': lease.id,
    #             'name': lease.name,
    #             'property': lease.property_id.name,
    #             'start_date': fields.Date.to_string(lease.start_date),
    #             'end_date': fields.Date.to_string(lease.end_date),
    #             'monthly_rent': lease.monthly_rent,
    #             'state': lease.state,
    #         } for lease in leases],
    #     })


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