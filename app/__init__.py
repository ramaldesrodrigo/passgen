from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_bcrypt import Bcrypt
from flask_jwt_extended import JWTManager
from config import get_config
import os

# Inicializar extensões
db = SQLAlchemy()
cors = CORS()
limiter = Limiter(key_func=get_remote_address)
bcrypt = Bcrypt()
jwt = JWTManager()

def create_app(env=None):
    """Factory function para criar a aplicação Flask"""
    
    app = Flask(__name__)
    
    # Carregar configuração
    if env is None:
        env = os.getenv('FLASK_ENV', 'development')
    
    config = get_config()
    app.config.from_object(config)
    
    # Inicializar extensões
    db.init_app(app)
    cors.init_app(app)
    limiter.init_app(app)
    bcrypt.init_app(app)
    jwt.init_app(app)
    
    # Registrar blueprints
    from app.routes import auth_bp, password_bp, user_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(password_bp)
    app.register_blueprint(user_bp)
    
    # Criar tabelas
    with app.app_context():
        db.create_all()
    
    return app
