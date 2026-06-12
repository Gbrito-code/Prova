from datetime import datetime, timedelta, timezone
from typing import Optional, List

from fastapi import Depends, Request, status
from jose import jwt, JWTError
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.usuario import Usuario


# =========================
# CONFIGURAÇÕES DE SEGURANÇA
# =========================

JWT_SECRET = "supersecretkeyforstockmanagementapi123!"
JWT_ALGORITHM = "HS256"
TOKEN_DURATION_MIN = 60

crypt_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# =========================
# EXCEÇÕES PERSONALIZADAS
# =========================

class NotAuthenticatedError(Exception):
    """Usuário não autenticado."""


class ForbiddenError(Exception):
    """Usuário sem permissão de acesso."""

    def __init__(self, detail: str = "Acesso negado"):
        self.detail = detail


# =========================
# FUNÇÕES DE SENHA
# =========================

def check_password(plain: str, hashed: str) -> bool:
    return crypt_context.verify(plain, hashed)


def hash_password(password: str) -> str:
    return crypt_context.hash(password)


# =========================
# JWT
# =========================

def generate_token(payload: dict, expires: Optional[timedelta] = None) -> str:
    data = payload.copy()

    expiration = (
        datetime.now(timezone.utc) + expires
        if expires
        else datetime.now(timezone.utc) + timedelta(minutes=TOKEN_DURATION_MIN)
    )

    data.update({"exp": expiration})
    return jwt.encode(data, JWT_SECRET, algorithm=JWT_ALGORITHM)


# =========================
# USUÁRIO ATUAL
# =========================

def fetch_logged_user(
    request: Request,
    db: Session = Depends(get_db)
) -> Usuario:

    token_value = request.cookies.get("access_token")

    if not token_value:
        raise NotAuthenticatedError()

    try:
        decoded = jwt.decode(token_value, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_email = decoded.get("sub")
    except JWTError:
        raise NotAuthenticatedError()

    if not user_email:
        raise NotAuthenticatedError()

    user = (
        db.query(Usuario)
        .filter(Usuario.email == user_email, Usuario.ativo.is_(True))
        .first()
    )

    if not user:
        raise NotAuthenticatedError()

    return user


# =========================
# CONTROLE DE PERMISSÃO (RBAC)
# =========================

class PermissionGuard:
    def __init__(self, roles: List[str]):
        self.roles_allowed = roles

    def __call__(self, user: Usuario = Depends(fetch_logged_user)) -> Usuario:
        if user.role not in self.roles_allowed:
            raise ForbiddenError("Você não tem permissão para acessar este recurso.")
        return user