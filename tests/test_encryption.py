import pytest
from app.encryption import encrypt_password, decrypt_password

def test_encrypt_decrypt():
    """Testar criptografia e descriptografia"""
    original = "MySuperSecretPassword123!"
    
    # Criptografar
    encrypted = encrypt_password(original)
    
    assert 'ciphertext' in encrypted
    assert 'iv' in encrypted
    assert 'auth_tag' in encrypted
    
    # Descriptografar
    decrypted = decrypt_password(
        encrypted['ciphertext'],
        encrypted['iv'],
        encrypted['auth_tag']
    )
    
    assert decrypted == original

def test_different_encryptions():
    """Testar que mesma senha produz criptografias diferentes"""
    password = "MyPassword123!"
    
    encrypted1 = encrypt_password(password)
    encrypted2 = encrypt_password(password)
    
    # Criptextos devem ser diferentes (IV aleatório)
    assert encrypted1['ciphertext'] != encrypted2['ciphertext']
    # Mas descriptografados devem ser iguais
    decrypted1 = decrypt_password(
        encrypted1['ciphertext'],
        encrypted1['iv'],
        encrypted1['auth_tag']
    )
    decrypted2 = decrypt_password(
        encrypted2['ciphertext'],
        encrypted2['iv'],
        encrypted2['auth_tag']
    )
    
    assert decrypted1 == decrypted2 == password
