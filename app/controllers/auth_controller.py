from fastapi import APIRouter, Depends, Request, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.usuario import Usuario
from app.auth import verify_password, create_access_token

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

@router.get("/login")
def get_login(request: Request):
    return templates.TemplateResponse(request=request, name="login.html", context={"request": request})

@router.post("/login")
def post_login(
    request: Request,
    email: str = Form(...),
    senha: str = Form(...),
    db: Session = Depends(get_db)
):
    usuario = db.query(Usuario).filter(Usuario.email == email).first()
    error = None
    
    if not usuario or not usuario.ativo or not verify_password(senha, usuario.senha_hash):
        error = "E-mail ou senha incorretos."
        return templates.TemplateResponse(request=request, name="login.html", context={"request": request, "error": error}, status_code=400)
        
    token_payload = {
        "sub": usuario.email,
        "id": usuario.id,
        "nome": usuario.nome,
        "role": usuario.role
    }
    access_token = create_access_token(data=token_payload)
    
    response = RedirectResponse(url="/produtos", status_code=303)
    response.set_cookie(
        key="access_token", 
        value=access_token, 
        httponly=True, 
        max_age=3600, 
        samesite="lax"
    )
    return response

@router.get("/logout")
def logout():
    response = RedirectResponse(url="/login", status_code=303)
    response.delete_cookie("access_token")
    return response
