import pytest
from app import create_app
from app.extensions import db
from app.models import User, Product
from datetime import date, timedelta
@pytest.fixture
def app():
    app=create_app({"TESTING":True,"SECRET_KEY":"test-secret","SQLALCHEMY_DATABASE_URI":"sqlite:///:memory:","WTF_CSRF_ENABLED":False})
    with app.app_context(): db.create_all(); yield app; db.drop_all()
@pytest.fixture
def client(app): return app.test_client()
def register(client,email): return client.post('/register',data={"name":"Test User","email":email,"password":"password123","confirm":"password123"},follow_redirects=True)
def test_registration_and_private_inventory(client):
    register(client,'a@example.com'); client.post('/products/add',data={"name":"Milk","category":"Grocery","quantity":1,"purchase_date":date.today().isoformat(),"expiry_date":(date.today()+timedelta(days=2)).isoformat()},follow_redirects=True)
    client.post('/logout'); register(client,'b@example.com'); response=client.get('/products/')
    assert b'Milk' not in response.data
def test_product_id_is_not_accessible_to_other_user(client):
    register(client,'a@example.com'); client.post('/products/add',data={"name":"Private item","category":"Medicine","quantity":1,"purchase_date":date.today().isoformat(),"expiry_date":date.today().isoformat()}); client.post('/logout'); register(client,'b@example.com')
    response=client.get('/products/1/edit'); assert response.status_code==404
