from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

from app.controllers.produto_controller import router as produto_router
from app.controllers.movimentacao_controller import router as movimentacao_router
from app.controllers.auth_controller import router as auth_router

app = FastAPI(
    title="Prova - Sistema de Estoque"
)

app.mount("/static", StaticFiles(directory="app/static"), name="static")

# Rotas
app.include_router(produto_router)
app.include_router(movimentacao_router)
app.include_router(auth_router)



@app.get("/")
def home():
    return FileResponse("app/static/index.html")