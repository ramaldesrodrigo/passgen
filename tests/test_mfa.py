import pytest
from app.mfa import mfa_manager, generate_mfa_secret, verify_mfa_token

def test_generate_secret():
    """Testar geração de secret MFA"""
    secret = generate_mfa_secret()
    
    assert secret is not None
    assert len(secret) > 0
    assert isinstance(secret, str)

def test_verify_token():
    """Testar verificação de token MFA"""
    secret = generate_mfa_secret()
    totp = mfa_manager.get_totp(secret)
    
    # Obter token atual
    token = totp.now()
    
    # Verificar token
    assert verify_mfa_token(secret, token) is True
    
    # Verificar token inválido
    assert verify_mfa_token(secret, '000000') is False

def test_recovery_codes():
    """Testar geração de códigos de recuperação"""
    codes = mfa_manager.generate_recovery_codes(10)
    
    assert len(codes) == 10
    assert all(len(code) == 8 for code in codes)
    assert len(set(codes)) == 10  # Todos únicos
