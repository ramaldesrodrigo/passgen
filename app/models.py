from app import db
from datetime import datetime
from sqlalchemy.dialects.sqlite import JSON

class User(db.Model):
    """Modelo de usuário"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    
    # MFA
    mfa_enabled = db.Column(db.Boolean, default=False)
    mfa_secret = db.Column(db.String(255), nullable=True)
    recovery_codes = db.Column(JSON, nullable=True)  # Lista de códigos de recuperação
    
    # Segurança
    login_attempts = db.Column(db.Integer, default=0)
    locked_until = db.Column(db.DateTime, nullable=True)
    last_login = db.Column(db.DateTime, nullable=True)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relações
    passwords = db.relationship('Password', backref='user', lazy=True, cascade='all, delete-orphan')
    audit_logs = db.relationship('AuditLog', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<User {self.email}>'

class Password(db.Model):
    """Modelo de senha armazenada"""
    __tablename__ = 'passwords'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    
    title = db.Column(db.String(255), nullable=False)
    username = db.Column(db.String(255), nullable=False)
    password_encrypted = db.Column(db.Text, nullable=False)  # Criptografado
    url = db.Column(db.String(500), nullable=True)
    category = db.Column(db.String(100), default='Outros')
    notes = db.Column(db.Text, nullable=True)
    
    # IV para criptografia (necessário para AES-GCM)
    iv = db.Column(db.String(255), nullable=False)
    # Tag de autenticação para validar integridade (AES-GCM)
    auth_tag = db.Column(db.String(255), nullable=False)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f'<Password {self.title}>'

class AuditLog(db.Model):
    """Modelo de log de auditoria"""
    __tablename__ = 'audit_logs'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    
    action = db.Column(db.String(50), nullable=False)  # 'login', 'view_password', 'add_password', etc
    resource = db.Column(db.String(255), nullable=True)  # Qual recurso foi acessado
    status = db.Column(db.String(20), default='success')  # 'success', 'failure'
    details = db.Column(JSON, nullable=True)  # Detalhes adicionais
    ip_address = db.Column(db.String(45), nullable=True)  # IPv4 ou IPv6
    user_agent = db.Column(db.String(500), nullable=True)
    
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    def __repr__(self):
        return f'<AuditLog {self.action} by user {self.user_id}>'
