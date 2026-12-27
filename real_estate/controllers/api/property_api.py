import json
from datetime import datetime

import odoo
from odoo import http
from odoo.http import request

from .common import TOKEN


class PropertyAPI(http.Controller):

    @http.route('/api/properties/<int:property_id>', type='http', auth='none', methods=['GET'], csrf=False)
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