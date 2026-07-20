#!/usr/bin/env python
"""Script para gerar chaves de segurança"""

import os
import sys
import base64
import secrets
from Crypto.Random import get_random_bytes

def generate_encryption_key():
    """
    Gerar chave AES-256 (32 bytes) em base64
    """
    key = get_random_bytes(32)  # 256 bits
    key_b64 = base64.b64encode(key).decode('utf-8')
    return key_b64

def generate_secret_key():
    """
    Gerar secret key para Flask
    """
    return secrets.token_hex(32)

def main():
    print("🔑 Gerador de Chaves de Segurança PassGen\n")
    
    # Gerar chaves
    encryption_key = generate_encryption_key()
    secret_key = generate_secret_key()
    
    print("✅ Chaves geradas com sucesso!\n")
    
    print("📋 Adicione estas variáveis ao seu arquivo .env:\n")
    print(f"ENCRYPTION_KEY={encryption_key}")
    print(f"SECRET_KEY={secret_key}")
    
    print("\n💡 Dicas:")
    print("1. Copie as chaves acima")
    print("2. Cole no arquivo .env na raiz do projeto")
    print("3. Nunca compartilhe estas chaves")
    print("4. Guarde em um local seguro")
    print("\n✅ Pronto para usar!")

if __name__ == '__main__':
    main()
