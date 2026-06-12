from app.auth import get_password_hash
from app.database import SessionLocal
from app.models.usuario import Usuario

USERS = [
    ("Admin", "admin@test.com", "admin123", "admin"),
    ("Funcionário", "funcionario@test.com", "func123", "funcionario"),
]


def seed_users():
    db = SessionLocal()

    try:
        for nome, email, senha, role in USERS:
            senha_hash = get_password_hash(senha)

            user = db.query(Usuario).filter_by(email=email).first()

            if user:
                user.senha_hash = senha_hash
                user.role = role
                user.ativo = True
                print(f"Atualizado: {email}")
            else:
                db.add(
                    Usuario(
                        nome=nome,
                        email=email,
                        senha_hash=senha_hash,
                        role=role,
                        ativo=True,
                    )
                )
                print(f"Criado: {email}")

        db.commit()

    finally:
        db.close()


if __name__ == "__main__":
    seed_users()