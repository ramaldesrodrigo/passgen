#!/usr/bin/env python
"""Script para inicializar o banco de dados"""

import os
import sys
from app import create_app, db

def init_database():
    """
    Inicializar banco de dados
    """
    print("\n🗄️  Inicializando banco de dados PassGen...\n")
    
    # Criar aplicação
    app = create_app()
    
    with app.app_context():
        # Criar tabelas
        db.create_all()
        print("✅ Tabelas criadas com sucesso!")
        
        # Informações do banco
        print(f"\n📊 Banco de dados: {app.config['SQLALCHEMY_DATABASE_URI']}")
        print("\n✅ Banco de dados inicializado com sucesso!")
        print("\n💡 Próximos passos:")
        print("1. Execute: python run.py")
        print("2. Acesse: http://localhost:5000")
        print("3. Registre-se como novo usuário")
        print("4. Configure MFA")
        print("5. Comece a gerenciar suas senhas!\n")

if __name__ == '__main__':
    try:
        init_database()
    except Exception as e:
        print(f"\n❌ Erro ao inicializar banco de dados: {str(e)}")
        sys.exit(1)
