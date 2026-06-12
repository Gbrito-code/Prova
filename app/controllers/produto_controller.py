from datetime import date
from fastapi import APIRouter, Depends, Request, Form
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.produto import Produto
from app.models.movimentacao import Movimentacao
from app.auth import get_current_user, RoleChecker
from app.models.usuario import Usuario

router = APIRouter(prefix="/produtos", tags=["produtos"])
templates = Jinja2Templates(directory="app/templates")

@router.get("")
def listar_produtos(
    request: Request,
    nome: str | None = None,
    data_cadastro: date | None = None,
    pagina: int = 1,
    limite: int = 10,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    if pagina < 1: pagina = 1
    
    consulta = db.query(Produto)
    if nome: consulta = consulta.filter(Produto.nome.ilike(f"%{nome}%"))
    if data_cadastro: consulta = consulta.filter(Produto.data_cadastro == data_cadastro)
    
    total = consulta.count()
    total_paginas = max(1, (total + limite - 1) // limite)
    
    produtos = consulta.order_by(Produto.id_produto.asc()).offset((pagina - 1) * limite).limit(limite).all()
    
    return templates.TemplateResponse(
        request=request,
        name="produtos/listar.html", 
        context={
            "request": request, 
            "produtos": produtos, 
            "current_user": current_user,
            "pagina": pagina,
            "total_paginas": total_paginas,
            "nome": nome or "",
            "data_cadastro": data_cadastro or ""
        }
    )

@router.get("/novo")
def novo_produto_form(request: Request, current_user: Usuario = Depends(RoleChecker(["admin", "funcionario"]))):
    return templates.TemplateResponse(request=request, name="produtos/form.html", context={"request": request, "produto": None, "current_user": current_user})

@router.post("/novo")
def salvar_produto(
    request: Request,
    nome: str = Form(...),
    quantidade_estoque: int = Form(...),
    valor_unitario: float = Form(...),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(RoleChecker(["admin", "funcionario"]))
):
    produto = Produto(nome=nome, quantidade_estoque=quantidade_estoque, valor_unitario=valor_unitario)
    db.add(produto)
    db.commit()
    return RedirectResponse(url="/produtos", status_code=303)

@router.get("/editar/{id_produto}")
def editar_produto_form(
    request: Request, 
    id_produto: int, 
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(RoleChecker(["admin", "funcionario"]))
):
    produto = db.query(Produto).filter(Produto.id_produto == id_produto).first()
    return templates.TemplateResponse(request=request, name="produtos/form.html", context={"request": request, "produto": produto, "current_user": current_user})

@router.post("/editar/{id_produto}")
def atualizar_produto(
    id_produto: int,
    nome: str = Form(...),
    quantidade_estoque: int = Form(...),
    valor_unitario: float = Form(...),
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(RoleChecker(["admin", "funcionario"]))
):
    produto = db.query(Produto).filter(Produto.id_produto == id_produto).first()
    if produto:
        produto.nome = nome
        produto.quantidade_estoque = quantidade_estoque
        produto.valor_unitario = valor_unitario
        db.commit()
    return RedirectResponse(url="/produtos", status_code=303)

@router.post("/excluir/{id_produto}")
def deletar_produto(
    id_produto: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(RoleChecker(["admin"]))
):
    produto = db.query(Produto).filter(Produto.id_produto == id_produto).first()
    if produto:
        db.query(Movimentacao).filter(Movimentacao.id_produto == id_produto).delete()
        db.delete(produto)
        db.commit()
    return RedirectResponse(url="/produtos", status_code=303)