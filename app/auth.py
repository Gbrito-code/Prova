from datetime import datetime, timedelta, timezone
from typing import Optional
from fastapi import Depends, Request, HTTPException, status
from fastapi.responses import RedirectResponse
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.usuario import Usuario

# Configurações do JWT
SECRET_KEY = "supersecretkeyforstockmanagementapi123!"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

class RequiresLoginException(Exception):
    pass

class AccessDeniedException(Exception):
    def __init__(self, message: str):
        self.message = message

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

def get_current_user(request: Request, db: Session = Depends(get_db)) -> Usuario:
    """Extrai o token JWT do cookie e retorna o usuário atual."""
    token = request.cookies.get("access_token")
    if not token:
        raise RequiresLoginException()
        
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            raise RequiresLoginException()
    except JWTError:
        raise RequiresLoginException()
        
    usuario = db.query(Usuario).filter(Usuario.email == email, Usuario.ativo == True).first()
    if usuario is None:
        raise RequiresLoginException()
        
    return usuario

class RoleChecker:
    def __init__(self, allowed_roles: list[str]):
        self.allowed_roles = allowed_roles

    def __call__(self, current_user: Usuario = Depends(get_current_user)) -> Usuario:
        if current_user.role not in self.allowed_roles:
            raise AccessDeniedException("Acesso negado: você não tem permissão para realizar esta ação.")
        return current_user
