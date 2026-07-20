import re
from datetime import datetime

class Validators:
    """Validadores de entrada"""
    
    @staticmethod
    def validate_email(email):
        """
        Validar formato de email
        """
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    @staticmethod
    def validate_password_strength(password):
        """
        Validar força da senha
        """
        if len(password) < 12:
            return False
        
        has_upper = any(c.isupper() for c in password)
        has_lower = any(c.islower() for c in password)
        has_digit = any(c.isdigit() for c in password)
        has_symbol = any(c in '!@#$%^&*()_+-=[]{}|;:,.<>?' for c in password)
        
        return all([has_upper, has_lower, has_digit, has_symbol])
    
    @staticmethod
    def validate_url(url):
        """
        Validar URL
        """
        pattern = r'^https?:\/\/.+$'
        return re.match(pattern, url) is not None if url else True
    
    @staticmethod
    def sanitize_input(value, max_length=255):
        """
        Sanitizar entrada de usuário
        """
        if not isinstance(value, str):
            return value
        
        # Remover espaços desnecessários
        value = value.strip()
        
        # Limitar comprimento
        value = value[:max_length]
        
        return value
