from fastapi import APIRouter, Depends, HTTPException, Form
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.usuario import Usuario

from passlib.context import CryptContext
from jose import jwt
from datetime import datetime, timedelta

from fastapi.security import HTTPBearer

router = APIRouter(prefix="/auth", tags=["Auth"])

# =========================
# CONFIGURADO SEGURANÇA
# =========================
SECRET_KEY = "estoque_secret_key"
ALGORITHM = "HS256"

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()


def verificar_senha(senha, hash_senha):
    return pwd_context.verify(senha, hash_senha)


def criar_token(data: dict, exp_minutes: int = 60):
    payload = data.copy()
    payload["exp"] = datetime.utcnow() + timedelta(minutes=exp_minutes)

    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


# =========================
# LOGIN
# =========================
@router.post("/login")
def login(
    email: str = Form(...),
    senha: str = Form(...),
    db: Session = Depends(get_db)
):

    usuario = db.query(Usuario).filter(Usuario.email == email).first()

    if usuario is None:
        raise HTTPException(status_code=404, detail="Não tem esse Usuario")

    if not verificar_senha(senha, usuario.senha_hash):
        raise HTTPException(status_code=401, detail="Senha Incorreta")

    token = criar_token({
        "id": usuario.id,
        "role": usuario.role,
        "nome": usuario.nome,
        "email": usuario.email
    })

    return {
        "access_token": token,
        "token_type": "bearer",
        "usuario": {
            "id": usuario.id,
            "nome": usuario.nome,
            "role": usuario.role
        }
    }


# =========================
# ADICIONADO - USUÁRIO LOGADO
# =========================
def get_current_user(token=Depends(security)):
    try:
        payload = jwt.decode(token.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except:
        raise HTTPException(status_code=401, detail="Token inválido")


# =========================
# ADICIONADO - ADMIN ONLY
# =========================
def admin_only(user=Depends(get_current_user)):
    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Acesso negado")
    return user