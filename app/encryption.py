import os
import base64
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad
from dotenv import load_dotenv

load_dotenv()

class EncryptionManager:
    """Gerenciador de criptografia AES-256-GCM"""
    
    def __init__(self):
        self.key = self._get_encryption_key()
    
    def _get_encryption_key(self):
        """Obter chave de criptografia do ambiente"""
        key_str = os.getenv('ENCRYPTION_KEY')
        if not key_str:
            raise ValueError('ENCRYPTION_KEY não está configurada')
        
        try:
            # Decodificar de base64
            key = base64.b64decode(key_str)
            if len(key) != 32:  # 256 bits = 32 bytes
                raise ValueError('Chave de criptografia deve ter 32 bytes (256 bits)')
            return key
        except Exception as e:
            raise ValueError(f'Erro ao carregar chave de criptografia: {str(e)}')
    
    def encrypt(self, plaintext):
        """
        Criptografar texto usando AES-256-GCM
        
        Args:
            plaintext (str): Texto para criptografar
        
        Returns:
            dict: {'ciphertext': str, 'iv': str, 'auth_tag': str}
        """
        # Gerar IV (Initialization Vector) aleatório
        iv = get_random_bytes(16)  # 128 bits
        
        # Criar cipher em modo GCM
        cipher = AES.new(self.key, AES.MODE_GCM, nonce=iv)
        
        # Criptografar dados
        if isinstance(plaintext, str):
            plaintext = plaintext.encode('utf-8')
        
        ciphertext = cipher.encrypt(plaintext)
        
        # Obter tag de autenticação
        auth_tag = cipher.digest()
        
        # Retornar em base64
        return {
            'ciphertext': base64.b64encode(ciphertext).decode('utf-8'),
            'iv': base64.b64encode(iv).decode('utf-8'),
            'auth_tag': base64.b64encode(auth_tag).decode('utf-8')
        }
    
    def decrypt(self, ciphertext_b64, iv_b64, auth_tag_b64):
        """
        Descriptografar texto usando AES-256-GCM
        
        Args:
            ciphertext_b64 (str): Texto criptografado em base64
            iv_b64 (str): IV em base64
            auth_tag_b64 (str): Tag de autenticação em base64
        
        Returns:
            str: Texto descriptografado
        
        Raises:
            ValueError: Se a autenticação falhar
        """
        try:
            # Decodificar de base64
            ciphertext = base64.b64decode(ciphertext_b64)
            iv = base64.b64decode(iv_b64)
            auth_tag = base64.b64decode(auth_tag_b64)
            
            # Criar cipher em modo GCM
            cipher = AES.new(self.key, AES.MODE_GCM, nonce=iv)
            
            # Descriptografar e verificar autenticação
            plaintext = cipher.decrypt_and_verify(ciphertext, auth_tag)
            
            return plaintext.decode('utf-8')
        
        except ValueError as e:
            raise ValueError('Falha na verificação de autenticação - dados corrompidos ou chave incorreta')
        except Exception as e:
            raise ValueError(f'Erro ao descriptografar: {str(e)}')

# Instância global
encryption_manager = EncryptionManager()

def encrypt_password(password):
    """Criptografar senha"""
    return encryption_manager.encrypt(password)

def decrypt_password(ciphertext, iv, auth_tag):
    """Descriptografar senha"""
    return encryption_manager.decrypt(ciphertext, iv, auth_tag)
