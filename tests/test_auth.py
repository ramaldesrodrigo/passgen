import pytest
from app import create_app, db
from app.models import User
from app.auth import auth_manager

@pytest.fixture
def app():
    app = create_app('testing')
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

def test_register_user(app):
    """Testar registro de usuário"""
    with app.app_context():
        success, message, user = auth_manager.register_user(
            'test@example.com',
            'TestPassword123!'
        )
        
        assert success is True
        assert user is not None
        assert user.email == 'test@example.com'

def test_password_strength(app):
    """Testar validação de força da senha"""
    weak_passwords = [
        'short',
        '12345678',
        'NoNumbers!',
        'nonuppercase123!'
    ]
    
    for pwd in weak_passwords:
        is_strong, msg = auth_manager.is_password_strong(pwd)
        assert is_strong is False

def test_login_user(app):
    """Testar login de usuário"""
    with app.app_context():
        # Registrar usuário
        auth_manager.register_user('test@example.com', 'TestPassword123!')
        
        # Fazer login
        success, message, user = auth_manager.login_user(
            'test@example.com',
            'TestPassword123!'
        )
        
        assert success is True
        assert user is not None
