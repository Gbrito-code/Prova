from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

from app.controllers.auth_controller import router as auth_router
from app.controllers.produto_controller import router as produto_router
from app.controllers.movimentacao_controller import router as movimentacao_router

app = FastAPI(
    title="Prova - Sistema de Estoque"
)

# Adiciona middleware de CORS para evitar problemas locais se necessário
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rotas de API
app.include_router(auth_router)
app.include_router(produto_router)
app.include_router(movimentacao_router)

# Servir arquivos estáticos do Frontend
app.mount("/static", StaticFiles(directory="app/static"), name="static")


# Servir a página principal (index.html) na raiz
@app.get("/")
def home():
    return FileResponse("app/static/index.html")