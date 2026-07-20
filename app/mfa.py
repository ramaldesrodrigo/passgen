import pyotp
import qrcode
from io import BytesIO
import base64
import secrets

class MFAManager:
    """Gerenciador de MFA (Multi-Factor Authentication) com TOTP"""
    
    def __init__(self, issuer_name='PassGen'):
        self.issuer_name = issuer_name
    
    def generate_secret(self):
        """
        Gerar novo secret para TOTP
        
        Returns:
            str: Secret em base32
        """
        return pyotp.random_base32()
    
    def get_totp(self, secret):
        """
        Obter instância TOTP
        
        Args:
            secret (str): Secret em base32
        
        Returns:
            pyotp.TOTP: Instância TOTP
        """
        return pyotp.TOTP(secret)
    
    def generate_qr_code(self, secret, user_email):
        """
        Gerar código QR para autenticador
        
        Args:
            secret (str): Secret TOTP em base32
            user_email (str): Email do usuário
        
        Returns:
            str: Código QR em base64
        """
        totp = self.get_totp(secret)
        provisioning_uri = totp.provisioning_uri(
            name=user_email,
            issuer_name=self.issuer_name
        )
        
        # Gerar QR code
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_L,
            box_size=10,
            border=4,
        )
        qr.add_data(provisioning_uri)
        qr.make(fit=True)
        
        img = qr.make_image(fill_color="black", back_color="white")
        
        # Converter para base64
        buffer = BytesIO()
        img.save(buffer, format='PNG')
        buffer.seek(0)
        img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
        
        return f"data:image/png;base64,{img_base64}"
    
    def verify_token(self, secret, token, window=1):
        """
        Verificar token TOTP
        
        Args:
            secret (str): Secret TOTP em base32
            token (str): Token de 6 dígitos
            window (int): Janela de tempo (padrão 1 = 30s antes e depois)
        
        Returns:
            bool: Token válido ou não
        """
        try:
            totp = self.get_totp(secret)
            # Usar janela para permitir pequenos desvios de relógio
            return totp.verify(token, valid_window=window)
        except:
            return False
    
    def generate_recovery_codes(self, count=10):
        """
        Gerar códigos de recuperação
        
        Args:
            count (int): Quantidade de códigos
        
        Returns:
            list: Lista de códigos de recuperação
        """
        codes = []
        for _ in range(count):
            code = secrets.token_hex(4).upper()  # 8 caracteres hexadecimais
            codes.append(code)
        return codes
    
    def verify_recovery_code(self, recovery_codes, code):
        """
        Verificar código de recuperação
        
        Args:
            recovery_codes (list): Lista de códigos disponíveis
            code (str): Código a verificar
        
        Returns:
            tuple: (válido, código_removido)
        """
        code_upper = code.upper().strip()
        if code_upper in recovery_codes:
            recovery_codes.remove(code_upper)
            return True, recovery_codes
        return False, recovery_codes

# Instância global
mfa_manager = MFAManager()

def generate_mfa_secret():
    """Gerar novo secret MFA"""
    return mfa_manager.generate_secret()

def generate_mfa_qr(secret, email):
    """Gerar QR code MFA"""
    return mfa_manager.generate_qr_code(secret, email)

def verify_mfa_token(secret, token):
    """Verificar token MFA"""
    return mfa_manager.verify_token(secret, token)

def generate_recovery_codes():
    """Gerar códigos de recuperação"""
    return mfa_manager.generate_recovery_codes()
