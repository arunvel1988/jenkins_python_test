import pytest
from app import app

@pytest.fixture
def client():
    app.testing = True
    return app.test_client()

def test_home(client):
    res = client.get('/')
    assert res.status_code == 200
    assert res.get_json() == {"message": "Welcome to the Flask API!"}

def test_hello(client):
    res = client.get('/hello/Aru')
    assert res.status_code == 200
    assert res.get_json() == {"message": "Hello, Aru!"}

def test_add(client):
    res = client.post('/add', json={'a': 2, 'b': 3})
    assert res.status_code == 200
    assert res.get_json() == {"result": 5}
