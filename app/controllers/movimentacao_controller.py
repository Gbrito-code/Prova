from fastapi import APIRouter, Depends, Request, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.movimentacao import Movimentacao
from app.models.produto import Produto
from app.auth import get_current_user
from app.models.usuario import Usuario

router = APIRouter(prefix="/movimentacoes", tags=["movimentacoes"])
templates = Jinja2Templates(directory="app/templates")

@router.get("")
def listar_movimentacoes(request: Request, db: Session = Depends(get_db), current_user: Usuario = Depends(get_current_user)):
    movimentacoes = db.query(Movimentacao).order_by(Movimentacao.data_hora.desc()).all()
    # Para o template, pode ser útil mapear id_produto para o nome do produto.
    # Mas as chaves estrangeiras com SQLAlchemy relationships poderiam ser usadas se estivessem configuradas.
    # Vamos buscar os produtos para exibir nomes.
    produtos = {p.id_produto: p.nome for p in db.query(Produto).all()}
    
    return templates.TemplateResponse(
        request=request,
        name="movimentacoes/listar.html", 
        context={"request": request, "movimentacoes": movimentacoes, "produtos": produtos, "current_user": current_user}
    )

@router.get("/nova")
def nova_movimentacao_form(request: Request, db: Session = Depends(get_db), current_user: Usuario = Depends(get_current_user)):
    produtos = db.query(Produto).all()
    return templates.TemplateResponse(
        request=request,
        name="movimentacoes/form.html", 
        context={"request": request, "produtos": produtos, "current_user": current_user}
    )

@router.post("/nova")
def registrar_movimentacao(
    request: Request,
    id_produto: int = Form(...),
    tipo: str = Form(...),
    quantidade: int = Form(...),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    produtos = db.query(Produto).all() # Necessário caso re-renderize o form
    produto = db.query(Produto).filter(Produto.id_produto == id_produto).first()
    
    if not produto:
        return templates.TemplateResponse(request=request, name="movimentacoes/form.html", context={"request": request, "produtos": produtos, "current_user": current_user, "error": "Produto não encontrado."})

    tipo = tipo.upper()
    if tipo not in ["ENTRADA", "SAIDA"]:
        return templates.TemplateResponse(request=request, name="movimentacoes/form.html", context={"request": request, "produtos": produtos, "current_user": current_user, "error": "Tipo inválido."})

    if tipo == "SAIDA":
        if quantidade > produto.quantidade_estoque:
            error_msg = f"Saída não permitida: estoque insuficiente. Disponível: {produto.quantidade_estoque}. Solicitado: {quantidade}."
            return templates.TemplateResponse(request=request, name="movimentacoes/form.html", context={"request": request, "produtos": produtos, "current_user": current_user, "error": error_msg})
        produto.quantidade_estoque -= quantidade
    elif tipo == "ENTRADA":
        produto.quantidade_estoque += quantidade

    movimentacao = Movimentacao(tipo=tipo, quantidade=quantidade, id_produto=id_produto, id_usuario=current_user.id)
    db.add(movimentacao)
    db.commit()

    return RedirectResponse(url="/movimentacoes", status_code=303)