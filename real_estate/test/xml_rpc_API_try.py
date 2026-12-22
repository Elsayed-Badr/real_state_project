import xmlrpc.client

url = 'http://100.93.173.65:8017'
db = 'real_state_db'
username = 'elsayed'
password = '1'

# Step 1: Authenticate
common = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/common')
uid = common.authenticate(db, username, password, {})

# Step 2: Get available properties
models = xmlrpc.client.ServerProxy(f'{url}/xmlrpc/2/object')

user = models.execute_kw(
    db, uid, password,
    'res.users', 'search_read',
    [[]],
    {'fields': ['name']}
)
print(user[0]['name'])

properties = models.execute_kw(
    db, uid, password,
    'real_estate.property', 'search_read',
    [[('available', '=', True)]],
    {'fields': ['name', 'price', 'bedrooms']}
)

print(properties)

tenant = models.execute_kw(
    db, uid, password,
    'real_estate.tenant', 'create',
    [[{
        'name': 'tenant 1',
        'email': 'tenant.doe1@example.com'
    }]]
)

print(tenant)