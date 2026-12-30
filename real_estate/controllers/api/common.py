from functools import wraps

from odoo.http import request

# TOKEN = "18cb047b5d3a06c7d3b8024bbe0faac5cf10b69a"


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