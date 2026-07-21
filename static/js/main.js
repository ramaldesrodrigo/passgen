// PassGen - JavaScript utilitário principal

// Função para fazer logout
function logout() {
    if (confirm('Tem certeza que deseja fazer logout?')) {
        window.location.href = '/auth/logout';
    }
}

// Função para copiar para a área de transferência
function copyToClipboard(text, message = 'Copiado!') {
    navigator.clipboard.writeText(text).then(() => {
        alert(message);
    }).catch(err => {
        alert('Erro ao copiar: ' + err);
    });
}

// Função para validar força da senha
function validatePasswordStrength(password) {
    const strength = {
        hasUpper: /[A-Z]/.test(password),
        hasLower: /[a-z]/.test(password),
        hasNumber: /\d/.test(password),
        hasSymbol: /[!@#$%^&*()_+\-=\[\]{};':"\\|,.<>\/?]/.test(password),
        isLongEnough: password.length >= 12
    };
    
    const score = Object.values(strength).filter(v => v).length;
    return {
        score,
        strength: score < 3 ? 'fraca' : score < 5 ? 'media' : 'forte',
        ...strength
    };
}

// Função para mostrar notificações
function showNotification(message, type = 'info') {
    const types = {
        'success': '#d4edda',
        'error': '#f8d7da',
        'warning': '#fff3cd',
        'info': '#d1ecf1'
    };
    
    const div = document.createElement('div');
    div.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: ${types[type] || types['info']};
        padding: 1rem 1.5rem;
        border-radius: 5px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        z-index: 9999;
        animation: slideIn 0.3s ease;
    `;
    div.textContent = message;
    
    document.body.appendChild(div);
    
    setTimeout(() => {
        div.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => div.remove(), 300);
    }, 3000);
}

// Estilos de animação
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
    
    @keyframes slideOut {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(100%);
            opacity: 0;
        }
    }
`;
document.head.appendChild(style);
