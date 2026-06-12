from fastapi import APIRouter, Depends, Request, Form, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.usuario import Usuario

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

# ==========================================
# LISTAR USUÁRIOS (Apenas Admin)
# ==========================================
@router.get("/usuarios")
def listar_usuarios(
    request: Request,
    db: Session = Depends(get_db)
):
    # Pega o papel guardado no cookie para validar segurança
    role_usuario = request.cookies.get("usuario_role")
    
    if role_usuario != "admin":
        return templates.TemplateResponse(
            request=request,
            name="error.html",
            context={"mensagem": "Acesso negado: Apenas administradores podem gerenciar usuários."}
        )

    usuarios = db.query(Usuario).all()
    return templates.TemplateResponse(
        request=request,
        name="usuarios/listar.html",
        context={"usuarios": usuarios}
    )

# ==========================================
# SALVAR NOVO USUÁRIO
# ==========================================
@router.post("/usuarios/novo")
def salvar_usuario(
    request: Request,
    nome: str = Form(...),
    email: str = Form(...),
    senha_hash: str = Form(...),
    role: str = Form(...), # Recebe 'admin' ou 'funcionario'
    db: Session = Depends(get_db)
):
    role_usuario = request.cookies.get("usuario_role")
    if role_usuario != "admin":
        return templates.TemplateResponse(
            request=request,
            name="error.html",
            context={"mensagem": "Operação não permitida."}
        )

    # Evita e-mails duplicados
    if db.query(Usuario).filter(Usuario.email == email).first():
        return templates.TemplateResponse(
            request=request,
            name="error.html",
            context={"mensagem": "Erro: Este e-mail já está cadastrado."}
        )

    novo_usuario = Usuario(
        nome=nome,
        email=email,
        senha_hash=senha_hash,
        role=role.lower(),
        ativo=True
    )
    db.add(novo_usuario)
    db.commit()

    return RedirectResponse(url="/usuarios", status_code=303)