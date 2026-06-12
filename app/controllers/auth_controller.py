import logging
from fastapi import APIRouter, Depends, HTTPException, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.usuario import Usuario

from passlib.context import CryptContext

router = APIRouter()

templates = Jinja2Templates(directory="app/templates")

# ==========================================
# CORREÇÃO DO ERRO DO PWD_CONTEXT (BCRYPT)
# ==========================================
# Desativa o log do passlib que causava o travamento com versões novas do bcrypt
logging.getLogger("passlib").setLevel(logging.ERROR)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def verificar_senha(senha, hash_senha):
    try:
        return pwd_context.verify(senha, hash_senha)
    except Exception:
        return False


# ==========================================
# GESTÃO DE SESSÃO SIMPLES
# ==========================================
def get_current_user_from_cookie(request: Request, db: Session = Depends(get_db)):
    usuario_id = request.cookies.get("usuario_id")
    if not usuario_id:
        return None
    
    try:
        # Busca usando 'id' exatamente como está na classe Usuario do seu Model
        usuario = db.query(Usuario).filter(Usuario.id == int(usuario_id)).first()
        if not usuario:
            return None
            
        return {
            "id": usuario.id,
            "nome": usuario.nome,
            "role": usuario.role
        }
    except Exception:
        return None


# ==========================================
# FORMULÁRIO DE LOGIN (Interface Gráfica)
# ==========================================
@router.get("/login")
def formulario_login(request: Request):
    return templates.TemplateResponse(
        request=request, 
        name="auth/login.html"
    )


# ==========================================
# PROCESSAR LOGIN
# ==========================================
@router.post("/login")
def login(
    request: Request,
    email: str = Form(...),
    senha: str = Form(...),
    db: Session = Depends(get_db)
):
    
    usuario = db.query(Usuario).filter(Usuario.email == email).first()

    # Aponta exatamente para o seu "error.html" se o usuário não for encontrado
    if usuario is None:
        return templates.TemplateResponse(
            request=request,
            name="error.html",
            context={"mensagem": "Usuário não encontrado"}
        )

    # Se a senha estiver incorreta
    if not verificar_senha(senha, usuario.senha_hash):
        return templates.TemplateResponse(
            request=request,
            name="error.html",
            context={"mensagem": "Senha incorreta"}
        )

    # Login bem-sucedido! Redireciona para a listagem de produtos que já está pronta
    resposta = RedirectResponse(url="/produtos", status_code=303)
    
    # Salva o ID do seu model de Usuário no cookie do navegador
    resposta.set_cookie(key="usuario_id", value=str(usuario.id), max_age=3600)
    
    # Padroniza a role salvando a primeira letra em maiúsculo ("Operador" ou "Administrador")
    role_ajustada = usuario.role.capitalize() if usuario.role else "Operador"
    resposta.set_cookie(key="usuario_role", value=role_ajustada, max_age=3600)

    return resposta


# ==========================================
# LOGOUT (Sair do Sistema)
# ==========================================
@router.get("/logout")
def logout():
    resposta = RedirectResponse(url="/login", status_code=303)
    resposta.delete_cookie("usuario_id")
    resposta.delete_cookie("usuario_role")
    return resposta