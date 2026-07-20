# PassGen - Gerenciador de Senhas Seguro

Um gerenciador de senhas moderno e seguro com autenticação MFA (Multi-Factor Authentication) e criptografia end-to-end.

## 🔐 Recursos de Segurança

- **Criptografia AES-256**: Todas as senhas são criptografadas com AES-256-GCM
- **MFA (Multi-Factor Authentication)**: Autenticação em dois fatores com TOTP (Time-based One-Time Password)
- **Hash de Senhas**: Senhas mestras hasheadas com bcrypt
- **Isolamento de Sessão**: Sessões seguras com tokens JWT
- **Proteção CSRF**: Proteção contra ataques CSRF
- **Rate Limiting**: Limitação de tentativas de login
- **Auditoria**: Log de todas as ações de acesso

## 📋 Pré-requisitos

- Python 3.9+
- pip (gerenciador de pacotes Python)
- Git
- SQLite3 (incluído no Python)

## 🚀 Instalação

### 1. Clone o repositório

```bash
git clone https://github.com/ramaldesrodrigo/passgen.git
cd passgen
```

### 2. Crie um ambiente virtual

**No Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**No macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Instale as dependências

```bash
pip install -r requirements.txt
```

### 4. Configure variáveis de ambiente

Crie um arquivo `.env` na raiz do projeto:

```env
# Flask Configuration
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=sua_chave_secreta_super_longa_e_aleatoria_aqui

# Database
DATABASE_URL=sqlite:///passgen.db

# Encryption
ENCRYPTION_KEY=sua_chave_de_criptografia_32_bytes_em_base64

# MFA
MFA_ENABLED=True
TOTP_ISSUER=PassGen

# Security
MAX_LOGIN_ATTEMPTS=5
LOCK_TIME_MINUTES=15
JWT_EXPIRATION_HOURS=24

# CORS
CORS_ORIGINS=http://localhost:5000,http://localhost:3000
```

### 5. Inicialize o banco de dados

```bash
python scripts/init_db.py
```

### 6. Execute a aplicação

```bash
python run.py
```

A aplicação estará disponível em `http://localhost:5000`

## 📁 Estrutura do Projeto

```
passgen/
├── app/
│   ├── __init__.py
│   ├── models.py              # Modelos de dados
│   ├── routes.py              # Rotas da aplicação
│   ├── auth.py                # Lógica de autenticação
│   ├── encryption.py          # Funções de criptografia
│   ├── mfa.py                 # Implementação de MFA/TOTP
│   ├── validators.py          # Validadores
│   └── utils.py               # Funções utilitárias
├── templates/
│   ├── base.html              # Template base
│   ├── login.html             # Página de login
│   ├── register.html          # Página de registro
│   ├── dashboard.html         # Dashboard principal
│   ├── add_password.html      # Adicionar senha
│   ├── edit_password.html     # Editar senha
│   ├── mfa_setup.html         # Configuração de MFA
│   └── settings.html          # Configurações
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── main.js
├── scripts/
│   ├── init_db.py             # Inicializar banco de dados
│   └── generate_keys.py       # Gerar chaves de criptografia
├── tests/
│   ├── test_auth.py
│   ├── test_encryption.py
│   └── test_mfa.py
├── requirements.txt           # Dependências do projeto
├── .env.example               # Exemplo de variáveis de ambiente
├── .gitignore
├── config.py                  # Configurações da aplicação
├── run.py                     # Arquivo principal
└── README.md
```

## 🔑 Gerando Chaves de Segurança

### Gerar chave de criptografia AES-256

```bash
python scripts/generate_keys.py
```

Este script irá gerar:
- Chave de criptografia de 32 bytes (256 bits) em base64
- Secret key para Flask

## 💻 Uso da Aplicação

### 1. Registro

1. Acesse `http://localhost:5000/register`
2. Preencha os dados:
   - Email
   - Senha mestra (mínimo 12 caracteres, com números, letras maiúsculas e símbolos)
   - Confirme a senha
3. Clique em "Registrar"

### 2. Ativação de MFA

1. Após o registro, você será redirecionado para a configuração de MFA
2. Escaneie o código QR com um aplicativo autenticador (Google Authenticator, Authy, Microsoft Authenticator)
3. Insira o código de 6 dígitos para confirmar
4. Guarde os códigos de recuperação em um local seguro

### 3. Login

1. Acesse `http://localhost:5000/login`
2. Insira seu email e senha mestra
3. Insira o código do autenticador MFA
4. Clique em "Entrar"

### 4. Adicionar Senhas

1. No dashboard, clique em "Adicionar Nova Senha"
2. Preencha:
   - Título/Nome (ex: Gmail, GitHub, etc)
   - Usuário/Email
   - Senha
   - URL (opcional)
   - Categoria
   - Notas (opcional)
3. Clique em "Salvar"

### 5. Gerenciar Senhas

- **Copiar Senha**: Clique no ícone de cópia (copiada por 30 segundos)
- **Editar**: Clique no botão de editar
- **Deletar**: Clique no botão de deletar (requer confirmação)
- **Buscar**: Use a barra de busca para encontrar senhas

## 🧪 Testes

Execute os testes com:

```bash
pytest tests/ -v
```

Para testes com cobertura:

```bash
pytest tests/ --cov=app --cov-report=html
```

## 🔄 Branches do Projeto

- **main**: Branch de produção (versão estável)
- **production**: Ambiente de produção
- **develop**: Ambiente de desenvolvimento

## 📝 Variáveis de Ambiente por Ambiente

### Desenvolvimento (develop)
```env
FLASK_ENV=development
FLASK_DEBUG=True
```

### Produção (production)
```env
FLASK_ENV=production
FLASK_DEBUG=False
DATABASE_URL=postgresql://user:pass@localhost/passgen_prod
```

## ⚠️ Boas Práticas de Segurança

1. **Nunca compartilhe sua senha mestra**
2. **Ative MFA assim que possível**
3. **Guarde os códigos de recuperação em segurança**
4. **Use senhas mestras fortes (mínimo 12 caracteres)**
5. **Faça logout após usar em computadores públicos**
6. **Atualize a aplicação regularmente**
7. **Não compartilhe o arquivo `.env`**
8. **Mantenha o navegador atualizado**
9. **Use HTTPS em produção (nunca HTTP)**
10. **Faça backup regular dos seus dados**

## 🛠️ Deploy em Produção

### Usando Gunicorn e Nginx

1. Instale Gunicorn:
```bash
pip install gunicorn
```

2. Execute com Gunicorn:
```bash
gunicorn --workers 4 --bind 0.0.0.0:8000 run:app
```

3. Configure Nginx como proxy reverso (veja documentação oficial)

### Variáveis de Ambiente em Produção

Certifique-se de definir em seu servidor:
- `FLASK_ENV=production`
- `FLASK_DEBUG=False`
- `SECRET_KEY` com valor aleatório forte
- `ENCRYPTION_KEY` com valor aleatório forte
- Certificado SSL/TLS

## 📚 Documentação Adicional

- [Flask Documentation](https://flask.palletsprojects.com/)
- [PyCryptodome](https://pycryptodome.readthedocs.io/)
- [PyOTP (TOTP)](https://pyotp.readthedocs.io/)
- [SQLAlchemy](https://sqlalchemy.org/)

## 🐛 Reportar Problemas

Encontre um bug? Abra uma issue no GitHub com:
- Descrição do problema
- Passos para reproduzir
- Versão do Python
- Sistema operacional

## 📄 Licença

MIT License - veja LICENSE.md

## 👨‍💻 Autor

Ramaldés Rodrigues

---

**⚠️ Aviso de Segurança**: Este projeto é fornecido como está. Para uso em produção crítica, recomenda-se auditoria de segurança profissional.
