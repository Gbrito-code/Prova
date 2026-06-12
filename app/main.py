from fastapi import FastAPI

from app.controllers.produto_controller import router as produto_router
from app.controllers.movimentacao_controller import router as movimentacao_router
from app.controllers.usuario_controller import router as usuario_router
app = FastAPI(
    title="Prova - Sistema de Estoque"
)


# Rotas
app.include_router(produto_router)
app.include_router(movimentacao_router)
app.include_router(usuario_router)

@app.get("/")
def home():
    return {
        "mensagem": "Sistema de Estoque"
    }