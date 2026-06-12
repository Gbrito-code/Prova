from fastapi import FastAPI,Request, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.controllers.produto_controller import router as produto_router
from app.controllers.movimentacao_controller import router as movimentacao_router
from app.auth import get_usuario_opcional
from app.controllers.auth_controller import router as auth_controller
app = FastAPI(
    title="Prova - Sistema de Estoque"
)

app.mount("/static", StaticFiles(directory="app/static"), name="static")

templates = Jinja2Templates(directory="app/templates")

# Rotas
app.include_router(produto_router)
app.include_router(movimentacao_router)
app.include_router(auth_controller)

@app.get("/")
def home(
    request: Request,
    usuario = Depends(get_usuario_opcional)
):
    #Tela não logado
    if usuario is None:
        return templates.TemplateResponse(
            request,
            "tela_inicio.html",
            {"request": request}
        )
    #Logado - exibir a tela de funcionarios
    return templates.TemplateResponse(
        request,
        "usuarios/admin_usuarios.html",
        {"request": request, "usuario": usuario}
    )