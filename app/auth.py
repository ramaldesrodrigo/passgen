from flask import current_app
from app import db, bcrypt
from app.models import User, AuditLog
from app.encryption import encrypt_password, decrypt_password
from app.mfa import verify_mfa_token, generate_recovery_codes
from datetime import datetime, timedelta
import os

class AuthManager:
    """Gerenciador de autenticação"""
    
    @staticmethod
    def is_password_strong(password):
        """
        Validar força da senha
        Requisitos: 12+ caracteres, letras, números, símbolos
        """
        if len(password) < 12:
            return False, "Senha deve ter no mínimo 12 caracteres"
        
        has_upper = any(c.isupper() for c in password)
        has_lower = any(c.islower() for c in password)
        has_digit = any(c.isdigit() for c in password)
        has_symbol = any(c in '!@#$%^&*()_+-=[]{}|;:,.<>?' for c in password)
        
        if not all([has_upper, has_lower, has_digit, has_symbol]):
            return False, "Senha deve conter maiúsculas, minúsculas, números e símbolos"
        
        return True, "Senha forte"
    
    @staticmethod
    def register_user(email, password):
        """
        Registrar novo usuário
        
        Returns:
            tuple: (sucesso, mensagem, usuário)
        """
        # Validar email
        if not email or '@' not in email:
            return False, "Email inválido", None
        
        # Verificar se email já existe
        if User.query.filter_by(email=email).first():
            return False, "Email já registrado", None
        
        # Validar força da senha
        is_strong, msg = AuthManager.is_password_strong(password)
        if not is_strong:
            return False, msg, None
        
        try:
            # Hash da senha
            password_hash = bcrypt.generate_password_hash(password).decode('utf-8')
            
            # Criar usuário
            user = User(
                email=email,
                password_hash=password_hash,
                mfa_enabled=False
            )
            
            db.session.add(user)
            db.session.commit()
            
            # Log de auditoria
            AuthManager.log_audit(user.id, 'register', 'user', 'success')
            
            return True, "Usuário registrado com sucesso", user
        
        except Exception as e:
            db.session.rollback()
            return False, f"Erro ao registrar: {str(e)}", None
    
    @staticmethod
    def login_user(email, password, mfa_token=None):
        """
        Fazer login do usuário
        
        Returns:
            tuple: (sucesso, mensagem, usuário)
        """
        user = User.query.filter_by(email=email).first()
        
        if not user:
            return False, "Email ou senha inválidos", None
        
        # Verificar se está bloqueado
        if user.locked_until and user.locked_until > datetime.utcnow():
            return False, "Conta bloqueada temporariamente. Tente novamente mais tarde", None
        
        # Verificar senha
        if not bcrypt.check_password_hash(user.password_hash, password):
            # Incrementar tentativas
            user.login_attempts += 1
            
            if user.login_attempts >= current_app.config['MAX_LOGIN_ATTEMPTS']:
                lock_time = current_app.config['LOCK_TIME_MINUTES']
                user.locked_until = datetime.utcnow() + timedelta(minutes=lock_time)
                db.session.commit()
                AuthManager.log_audit(user.id, 'login', 'user', 'failure', {'reason': 'tentativas_excedidas'})
                return False, "Muitas tentativas. Conta bloqueada temporariamente", None
            
            db.session.commit()
            AuthManager.log_audit(user.id, 'login', 'user', 'failure', {'reason': 'senha_invalida'})
            return False, "Email ou senha inválidos", None
        
        # Verificar MFA se ativado
        if user.mfa_enabled:
            if not mfa_token:
                return False, "MFA requerido", user
            
            if not verify_mfa_token(user.mfa_secret, mfa_token):
                AuthManager.log_audit(user.id, 'login', 'user', 'failure', {'reason': 'mfa_invalido'})
                return False, "Código MFA inválido", None
        
        # Reset tentativas e desbloquear
        user.login_attempts = 0
        user.locked_until = None
        user.last_login = datetime.utcnow()
        db.session.commit()
        
        AuthManager.log_audit(user.id, 'login', 'user', 'success')
        return True, "Login realizado com sucesso", user
    
    @staticmethod
    def setup_mfa(user):
        """
        Configurar MFA para usuário
        
        Returns:
            tuple: (secret, qr_code, recovery_codes)
        """
        from app.mfa import generate_mfa_secret, generate_mfa_qr, generate_recovery_codes as gen_codes
        
        secret = generate_mfa_secret()
        qr_code = generate_mfa_qr(secret, user.email)
        recovery_codes = gen_codes()
        
        return secret, qr_code, recovery_codes
    
    @staticmethod
    def confirm_mfa(user, token, secret, recovery_codes):
        """
        Confirmar MFA
        
        Returns:
            tuple: (sucesso, mensagem)
        """
        if not verify_mfa_token(secret, token):
            return False, "Código MFA inválido"
        
        try:
            user.mfa_enabled = True
            user.mfa_secret = secret
            user.recovery_codes = recovery_codes
            db.session.commit()
            
            AuthManager.log_audit(user.id, 'mfa_setup', 'user', 'success')
            return True, "MFA ativado com sucesso"
        
        except Exception as e:
            db.session.rollback()
            return False, f"Erro ao ativar MFA: {str(e)}"
    
    @staticmethod
    def log_audit(user_id, action, resource=None, status='success', details=None, ip_address=None, user_agent=None):
        """
        Registrar ação de auditoria
        """
        try:
            from flask import request
            
            if not ip_address:
                ip_address = request.remote_addr if request else None
            
            if not user_agent:
                user_agent = request.headers.get('User-Agent') if request else None
            
            audit_log = AuditLog(
                user_id=user_id,
                action=action,
                resource=resource,
                status=status,
                details=details,
                ip_address=ip_address,
                user_agent=user_agent
            )
            
            db.session.add(audit_log)
            db.session.commit()
        except:
            pass  # Não falhar a requisição se o log falhar

auth_manager = AuthManager()
