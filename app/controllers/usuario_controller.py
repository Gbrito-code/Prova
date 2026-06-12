from fastapi import APIRouter, Depends, Request
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.usuario import Usuario

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")

@router.get("/usuarios")
def listar_usuarios(
    request: Request,
    db: Session = Depends(get_db)
):
    usuarios = db.query(Usuario).all()

    return templates.TemplateResponse(
        request=request,
        name="usuarios/listar.html",
        context={
            "usuarios": usuarios
        }
    )