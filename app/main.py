from fastapi import FastAPI
from fastapi.responses import RedirectResponse

# Importando os seus controladores existentes
from app.controllers import auth_controller, produto_controller, movimentacao_controller

app = FastAPI()

# Inclui as rotas do seu sistema no FastAPI
app.include_router(auth_controller.router)
app.include_router(produto_controller.router)
app.include_router(movimentacao_controller.router)

# CORREÇÃO DA ROTA RAIZ: Quando acessar http://127.0.0.1:8000/ joga direto para o login
@app.get("/")
def raiz():
    return RedirectResponse(url="/login", status_code=303)