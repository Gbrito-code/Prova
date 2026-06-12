from fastapi import APIRouter, Depends, Request, Form, status
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.usuario import Usuario
from app.auth import verify_password, create_access_token

router = APIRouter(tags=["Autenticação"])

templates = Jinja2Templates(directory="app/templates")


@router.get("/login")
async def tela_login(request: Request):
    return templates.TemplateResponse(
        "login.html",
        {
            "request": request
        }
    )


@router.post("/login")
async def autenticar_usuario(
    request: Request,
    email: str = Form(...),
    senha: str = Form(...),
    db: Session = Depends(get_db)
):
    usuario_encontrado = (
        db.query(Usuario)
        .filter(Usuario.email == email)
        .first()
    )

    login_valido = (
        usuario_encontrado
        and usuario_encontrado.ativo
        and verify_password(senha, usuario_encontrado.senha_hash)
    )

    if not login_valido:
        return templates.TemplateResponse(
            "login.html",
            {
                "request": request,
                "error": "Credenciais inválidas."
            },
            status_code=status.HTTP_401_UNAUTHORIZED
        )

    dados_token = {
        "sub": usuario_encontrado.email,
        "usuario_id": usuario_encontrado.id,
        "nome_usuario": usuario_encontrado.nome,
        "perfil": usuario_encontrado.role
    }

    jwt_token = create_access_token(data=dados_token)

    resposta = RedirectResponse(
        url="/produtos",
        status_code=status.HTTP_303_SEE_OTHER
    )

    resposta.set_cookie(
        key="access_token",
        value=jwt_token,
        httponly=True,
        max_age=3600,
        samesite="lax"
    )

    return resposta


@router.get("/logout")
async def encerrar_sessao():
    resposta = RedirectResponse(
        url="/login",
        status_code=status.HTTP_303_SEE_OTHER
    )

    resposta.delete_cookie("access_token")

    return resposta