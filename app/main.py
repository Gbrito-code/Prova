from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from app.auth import RequiresLoginException, AccessDeniedException
from app.controllers.auth_controller import router as auth_router
from app.controllers.produto_controller import router as produto_router
from app.controllers.movimentacao_controller import router as movimentacao_router

app = FastAPI(title="Prova - Sistema de Estoque (SSR)")

templates = Jinja2Templates(directory="app/templates")

# Exceção de Login: Redireciona para /login
@app.exception_handler(RequiresLoginException)
async def requires_login_exception_handler(request: Request, exc: RequiresLoginException):
    return RedirectResponse(url="/login")

# Exceção de Acesso Negado: Renderiza template de erro
@app.exception_handler(AccessDeniedException)
async def access_denied_exception_handler(request: Request, exc: AccessDeniedException):
    return templates.TemplateResponse(
        request=request,
        name="layout.html", 
        context={"request": request, "error_message": exc.message}, 
        status_code=403
    )

app.include_router(auth_router)
app.include_router(produto_router)
app.include_router(movimentacao_router)

@app.get("/")
def home():
    return RedirectResponse(url="/produtos")