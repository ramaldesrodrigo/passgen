from flask import Blueprint, render_template, request, jsonify, session, redirect, url_for
from app import db, limiter
from app.models import User, Password, AuditLog
from app.auth import auth_manager
from app.encryption import encrypt_password, decrypt_password
from app.validators import Validators
from functools import wraps
from datetime import datetime
import json

# Blueprints
auth_bp = Blueprint('auth', __name__, url_prefix='/auth')
password_bp = Blueprint('password', __name__, url_prefix='/password')
user_bp = Blueprint('user', __name__, url_prefix='/user')

# Middleware de autenticação
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

# ==================== AUTH ROUTES ====================

@auth_bp.route('/register', methods=['GET', 'POST'])
@limiter.limit("5 per minute")
def register():
    """Registrar novo usuário"""
    if request.method == 'GET':
        return render_template('register.html')
    
    data = request.get_json()
    email = data.get('email', '').lower().strip()
    password = data.get('password')
    password_confirm = data.get('password_confirm')
    
    # Validar dados
    if not email or not password:
        return jsonify({'success': False, 'message': 'Email e senha são obrigatórios'}), 400
    
    if not Validators.validate_email(email):
        return jsonify({'success': False, 'message': 'Email inválido'}), 400
    
    if password != password_confirm:
        return jsonify({'success': False, 'message': 'Senhas não conferem'}), 400
    
    # Registrar usuário
    success, message, user = auth_manager.register_user(email, password)
    
    if success:
        session['user_id'] = user.id
        return jsonify({'success': True, 'message': message, 'redirect': url_for('auth.setup_mfa')})
    else:
        return jsonify({'success': False, 'message': message}), 400

@auth_bp.route('/login', methods=['GET', 'POST'])
@limiter.limit("5 per minute")
def login():
    """Login do usuário"""
    if request.method == 'GET':
        return render_template('login.html')
    
    data = request.get_json()
    email = data.get('email', '').lower().strip()
    password = data.get('password')
    mfa_token = data.get('mfa_token')
    
    if not email or not password:
        return jsonify({'success': False, 'message': 'Email e senha são obrigatórios'}), 400
    
    success, message, user = auth_manager.login_user(email, password, mfa_token)
    
    if success:
        session['user_id'] = user.id
        return jsonify({'success': True, 'message': message, 'redirect': url_for('password.dashboard')})
    else:
        status_code = 401 if message == 'MFA requerido' else 400
        return jsonify({'success': False, 'message': message}), status_code

@auth_bp.route('/logout')
def logout():
    """Logout do usuário"""
    user_id = session.get('user_id')
    if user_id:
        auth_manager.log_audit(user_id, 'logout', 'user', 'success')
    session.clear()
    return redirect(url_for('auth.login'))

@auth_bp.route('/setup-mfa', methods=['GET', 'POST'])
@login_required
def setup_mfa():
    """Configurar MFA"""
    user = User.query.get(session['user_id'])
    
    if request.method == 'GET':
        secret, qr_code, recovery_codes = auth_manager.setup_mfa(user)
        session['mfa_setup_secret'] = secret
        session['mfa_setup_recovery_codes'] = recovery_codes
        
        return render_template('mfa_setup.html', 
                             qr_code=qr_code,
                             recovery_codes=recovery_codes)
    
    data = request.get_json()
    token = data.get('token')
    secret = session.get('mfa_setup_secret')
    recovery_codes = session.get('mfa_setup_recovery_codes')
    
    if not token or not secret:
        return jsonify({'success': False, 'message': 'Dados inválidos'}), 400
    
    success, message = auth_manager.confirm_mfa(user, token, secret, recovery_codes)
    
    if success:
        session.pop('mfa_setup_secret', None)
        session.pop('mfa_setup_recovery_codes', None)
        return jsonify({'success': True, 'message': message, 'redirect': url_for('password.dashboard')})
    else:
        return jsonify({'success': False, 'message': message}), 400

# ==================== PASSWORD ROUTES ====================

@password_bp.route('/dashboard')
@login_required
def dashboard():
    """Dashboard de senhas"""
    user = User.query.get(session['user_id'])
    passwords = Password.query.filter_by(user_id=user.id).all()
    
    return render_template('dashboard.html', 
                         user=user,
                         passwords=passwords,
                         password_count=len(passwords))

@password_bp.route('/add', methods=['GET', 'POST'])
@login_required
@limiter.limit("10 per minute")
def add_password():
    """Adicionar nova senha"""
    if request.method == 'GET':
        return render_template('add_password.html')
    
    data = request.get_json()
    user = User.query.get(session['user_id'])
    
    # Validar dados
    title = Validators.sanitize_input(data.get('title'))
    username = Validators.sanitize_input(data.get('username'))
    password = data.get('password')
    url = data.get('url', '')
    category = Validators.sanitize_input(data.get('category', 'Outros'), 100)
    notes = Validators.sanitize_input(data.get('notes', ''), 500)
    
    if not title or not username or not password:
        return jsonify({'success': False, 'message': 'Título, usuário e senha são obrigatórios'}), 400
    
    if url and not Validators.validate_url(url):
        return jsonify({'success': False, 'message': 'URL inválida'}), 400
    
    try:
        # Criptografar senha
        encrypted_data = encrypt_password(password)
        
        # Criar registro
        pwd = Password(
            user_id=user.id,
            title=title,
            username=username,
            password_encrypted=encrypted_data['ciphertext'],
            iv=encrypted_data['iv'],
            auth_tag=encrypted_data['auth_tag'],
            url=url,
            category=category,
            notes=notes
        )
        
        db.session.add(pwd)
        db.session.commit()
        
        auth_manager.log_audit(user.id, 'add_password', f'password:{pwd.id}', 'success')
        
        return jsonify({'success': True, 'message': 'Senha salva com sucesso', 'password_id': pwd.id})
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Erro ao salvar: {str(e)}'}), 500

@password_bp.route('/<int:password_id>/view', methods=['GET'])
@login_required
def view_password(password_id):
    """Visualizar senha"""
    password = Password.query.get(password_id)
    
    if not password or password.user_id != session['user_id']:
        return jsonify({'success': False, 'message': 'Senha não encontrada'}), 404
    
    try:
        # Descriptografar senha
        decrypted = decrypt_password(password.password_encrypted, password.iv, password.auth_tag)
        
        auth_manager.log_audit(session['user_id'], 'view_password', f'password:{password_id}', 'success')
        
        return jsonify({
            'success': True,
            'password': decrypted
        })
    
    except Exception as e:
        return jsonify({'success': False, 'message': f'Erro ao descriptografar: {str(e)}'}), 500

@password_bp.route('/<int:password_id>/delete', methods=['DELETE'])
@login_required
def delete_password(password_id):
    """Deletar senha"""
    password = Password.query.get(password_id)
    
    if not password or password.user_id != session['user_id']:
        return jsonify({'success': False, 'message': 'Senha não encontrada'}), 404
    
    try:
        db.session.delete(password)
        db.session.commit()
        
        auth_manager.log_audit(session['user_id'], 'delete_password', f'password:{password_id}', 'success')
        
        return jsonify({'success': True, 'message': 'Senha deletada com sucesso'})
    
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Erro ao deletar: {str(e)}'}), 500

# ==================== USER ROUTES ====================

@user_bp.route('/profile')
@login_required
def profile():
    """Perfil do usuário"""
    user = User.query.get(session['user_id'])
    return render_template('settings.html', user=user)

@user_bp.route('/audit-logs')
@login_required
def audit_logs():
    """Visualizar logs de auditoria"""
    user = User.query.get(session['user_id'])
    logs = AuditLog.query.filter_by(user_id=user.id).order_by(AuditLog.created_at.desc()).limit(100).all()
    
    return jsonify({
        'success': True,
        'logs': [{
            'action': log.action,
            'resource': log.resource,
            'status': log.status,
            'ip_address': log.ip_address,
            'created_at': log.created_at.isoformat()
        } for log in logs]
    })

# ==================== ROTAS ESTÁTICAS ====================

@auth_bp.route('/')
def index():
    """Página inicial"""
    if 'user_id' in session:
        return redirect(url_for('password.dashboard'))
    return redirect(url_for('auth.login'))
