from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.orm import Session
from jose import jwt  # Usando a biblioteca do seu requirements.txt

from app.database import get_db
from app.models.usuario import Usuario

router = APIRouter(tags=["Autenticação"])

# Configurações obrigatórias para o token funcionar
SECRET_KEY = "SENAI_ESTOQUE_SECRET"
ALGORITHM = "HS256"

# Modelo de dados que o JavaScript envia
class LoginSchema(BaseModel):
    email: str
    password: str

# =====================================================================
# ROTA DE LOGIN (POST /login)
# =====================================================================
@router.post("/login")
def login(dados_login: LoginSchema, db: Session = Depends(get_db)):
    # 1. Busca o usuário pelo e-mail na tabela 'usuarios'
    usuario = db.query(Usuario).filter(Usuario.email == dados_login.email).first()
    
    # 2. Valida se o usuário existe e se está ativo
    if not usuario or not usuario.ativo:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, 
            detail="E-mail ou senha incorretos."
        )
    
    # 3. Compara a senha digitada diretamente com o texto puro do seu script.sql
    if usuario.senha_hash != dados_login.password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, 
            detail="E-mail ou senha incorretos."
        )
        
    # 4. Monta o payload guardando o ID e a Role ('admin' ou 'funcionario')
    dados_token = {
        "id": usuario.id,
        "role": usuario.role
    }
    
    # 5. Codifica o Token JWT de forma limpa usando a biblioteca python-jose
    token_gerado = jwt.encode(dados_token, SECRET_KEY, algorithm=ALGORITHM)
    
    # 6. Retorna o token para o navegador salvar no localStorage
    return {
        "access_token": token_gerado,
        "token_type": "bearer",
        "role": usuario.role
    }