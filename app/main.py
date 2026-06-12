from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.controllers.produto_controller import router as produto_router
from app.controllers.movimentacao_controller import router as movimentacao_router
from app.controllers.auth_controller import router as auth_router

app = FastAPI(
    title="Prova - Sistema de Estoque"
)

# Configura o local onde estão os arquivos HTML (Jinja2)
templates = Jinja2Templates(directory="app/templates")

# Rotas do Sistema
app.include_router(auth_router)
app.include_router(produto_router)
app.include_router(movimentacao_router)


# ROTA PRINCIPAL ALTERADA: Agora ela renderiza a tela HTML em vez de JSON puro
@app.get("/")
def home(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="login.html"  # Quando entrar no sistema, abre direto a tela de login
    )