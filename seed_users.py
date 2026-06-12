"""Cria ou atualiza usuários de teste com senhas bcrypt."""
from app.auth import get_password_hash
from app.database import SessionLocal
from app.models.usuario import Usuario

USUARIOS = [
    {"nome": "Admin", "email": "admin@test.com", "senha": "admin123", "role": "admin"},
    {"nome": "Funcionário", "email": "funcionario@test.com", "senha": "func123", "role": "funcionario"},
]


def main():
    db = SessionLocal()
    try:
        for dados in USUARIOS:
            user = db.query(Usuario).filter(Usuario.email == dados["email"]).first()
            senha_hash = get_password_hash(dados["senha"])
            if user:
                user.senha_hash = senha_hash
                user.role = dados["role"]
                user.ativo = True
                print(f"Atualizado: {dados['email']} / {dados['senha']} ({dados['role']})")
            else:
                db.add(Usuario(
                    nome=dados["nome"],
                    email=dados["email"],
                    senha_hash=senha_hash,
                    role=dados["role"],
                    ativo=True,
                ))
                print(f"Criado: {dados['email']} / {dados['senha']} ({dados['role']})")
        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    main()
