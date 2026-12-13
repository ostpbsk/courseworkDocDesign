import pytest
pytest.importorskip('flask')
pytest.importorskip('dotenv')
from app.main import create_app
from app.models import Base, User
from werkzeug.security import generate_password_hash


@pytest.fixture
def client(tmp_path):
    app = create_app(f'sqlite:///{tmp_path / "api.db"}', 'test-secret-for-testing-only-1234567890')
    app.config['TESTING'] = True
    Base.metadata.create_all(app.extensions['warehouse_engine'])
    with app.extensions['warehouse_session_factory'].begin() as db:
        db.add_all([User(username='admin', password_hash=generate_password_hash('administrator123'), role='admin'), User(username='employee', password_hash=generate_password_hash('employee123'), role='employee')])
    return app.test_client()


def login(client, username, password):
    response = client.post('/api/auth/login', json={'username': username, 'password': password})
    assert response.status_code == 200
    return {'Authorization': 'Bearer ' + response.json['token']}


def test_roles_and_inventory_flow(client):
    admin = login(client, 'admin', 'administrator123')
    employee = login(client, 'employee', 'employee123')
    assert client.get('/api/products').status_code == 401
    assert client.get('/api/admin/users', headers=employee).status_code == 403
    partner_data = {'name': 'Supplier', 'kind': 'supplier', 'email': '', 'phone': '', 'address': '', 'active': True}
    assert client.post('/api/partners', headers=employee, json=partner_data).status_code == 403
    supplier = client.post('/api/partners', headers=admin, json=partner_data)
    assert supplier.status_code == 201
    customer = client.post('/api/partners', headers=admin, json={**partner_data, 'name': 'Customer', 'kind': 'customer'})
    assert customer.status_code == 201
    product = client.post('/api/products', headers=admin, json={'name': 'Product', 'sku': 'SKU-01', 'supplier_id': supplier.json['id'], 'quantity': 5, 'min_stock': 2, 'price': '10.50'})
    assert product.status_code == 201
    movement = client.post('/api/movements', headers=employee, json={'kind': 'shipment', 'product_id': product.json['id'], 'quantity': 3, 'partner_id': customer.json['id'], 'note': ''})
    assert movement.status_code == 201
    assert movement.json['balance_after'] == 2
    assert client.get(f'/api/documents/{movement.json["document_id"]}', headers=employee).json['kind'] == 'shipment_invoice'
    notices = client.get('/api/notifications', headers=employee).json
    assert len(notices) == 1
    assert client.patch(f'/api/notifications/{notices[0]["id"]}/read', headers=employee).json['read_at']
    assert client.get('/api/reports/valuation', headers=employee).json['totals']['value'] == '21.00'
    assert client.get('/api/dashboard', headers=employee).json['units'] == 2
    assert client.post('/api/movements', headers=employee, json={'kind': 'shipment', 'product_id': product.json['id'], 'quantity': 3, 'partner_id': customer.json['id']}).status_code == 409
