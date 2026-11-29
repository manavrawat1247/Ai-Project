import pytest
from fastapi.testclient import TestClient
from backend.main import app

client = TestClient(app)

def test_health():
    response = client.get('/health')
    assert response.status_code == 200
    assert response.json() == {'status': 'ok'}

def test_feedback():
    payload = {
        'name': 'Test User',
        'email': 'test@example.com',
        'message': 'Hello world'
    }
    response = client.post('/feedback', json=payload)
    assert response.status_code == 201
    assert response.json() == {'detail': 'Feedback received'}
