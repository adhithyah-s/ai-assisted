from werkzeug.security import generate_password_hash

from app.extensions import db
from app.models import User


def add_user(client, active=True):
    with client.application.app_context():
        db.session.add(User(email="admin@sms.test", password_hash=generate_password_hash("Admin@123"),
                            role="admin", display_name="Admin", is_active=active))
        db.session.commit()


def test_login_and_restore_session(client):
    add_user(client)
    response = client.post('/api/v1/auth/login', json={"email": "ADMIN@sms.test", "password": "Admin@123"})
    assert response.status_code == 200
    token = response.json['data']['access_token']
    restored = client.get('/api/v1/auth/me', headers={"Authorization": f"Bearer {token}"})
    assert restored.json['data']['email'] == 'admin@sms.test'
    assert 'password_hash' not in restored.json['data']


def test_invalid_and_inactive_login(client):
    add_user(client, active=False)
    for password in ['Admin@123', 'wrong']:
        assert client.post('/api/v1/auth/login', json={"email": "admin@sms.test", "password": password}).status_code == 401
    assert client.get('/api/v1/auth/me').status_code == 401
    assert client.post('/api/v1/auth/login', json={"email": "bad"}).status_code == 422


def test_password_change(client):
    add_user(client)
    token = client.post('/api/v1/auth/login', json={"email": "admin@sms.test", "password": "Admin@123"}).json['data']['access_token']
    headers = {"Authorization": f"Bearer {token}"}
    assert client.post('/api/v1/auth/change-password', headers=headers, json={"current_password": "wrong", "new_password": "Password123"}).status_code == 422
    assert client.post('/api/v1/auth/change-password', headers=headers, json={"current_password": "Admin@123", "new_password": "Password123"}).status_code == 200
    assert client.post('/api/v1/auth/login', json={"email": "admin@sms.test", "password": "Admin@123"}).status_code == 401
    assert client.post('/api/v1/auth/login', json={"email": "admin@sms.test", "password": "Password123"}).status_code == 200
