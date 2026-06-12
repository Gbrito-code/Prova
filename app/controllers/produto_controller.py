from datetime import datetime
from app.models.movimentacao import Movimentacao
from fastapi import APIRouter, Depends, Request, Form, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.produto import Produto


router = APIRouter()

templates = Jinja2Templates(directory="app/templates")


# ==========================================
# LISTAR PRODUTOS
# ==========================================
@router.get("/produtos")
def listar_produtos(
    request: Request,
    nome: str | None = None,
    data_inicio: str | None = None,
    data_fim: str | None = None,
    pagina: int = 1,
    limite: int = 10,
    db: Session = Depends(get_db)
):

    consulta = db.query(Produto)

    if nome:
        consulta = consulta.filter(
            Produto.nome.ilike(f"%{nome}%")
        )

    if data_inicio:
        consulta = consulta.filter(
            Produto.data_cadastro >= data_inicio
        )

    if data_fim:
        consulta = consulta.filter(
            Produto.data_cadastro <= data_fim
        )

    produtos = (
        consulta
        .offset((pagina - 1) * limite)
        .limit(limite)
        .all()
    )

    return templates.TemplateResponse(
        request=request,
        name="produtos/listar.html",
        context={
            "produtos": produtos,
            "role": "admin"
        }
    )


# ==========================================
# FORMULÁRIO NOVO PRODUTO
# ==========================================
@router.get("/produtos/novo")
def novo_produto(
    request: Request
):

    return templates.TemplateResponse(
        request=request,
        name="produtos/novo.html"
    )


# ==========================================
# SALVAR PRODUTO
# ==========================================
@router.post("/produtos/novo")
def salvar_produto(
    nome: str = Form(...),
    quantidade_estoque: int = Form(...),
    valor_unitario: float = Form(...),
    db: Session = Depends(get_db)
):

    produto = Produto(
        nome=nome,
        quantidade_estoque=quantidade_estoque,
        valor_unitario=valor_unitario
    )

    db.add(produto)
    db.commit()

    return RedirectResponse(
        url="/produtos",
        status_code=303
    )


# ==========================================
# DETALHAR PRODUTO
# ==========================================
@router.get("/produtos/{id_produto}")
def detalhar_produto(
    request: Request,
    id_produto: int,
    db: Session = Depends(get_db)
):

    produto = (
        db.query(Produto)
        .filter(
            Produto.id_produto == id_produto
        )
        .first()
    )

    if produto is None:
        raise HTTPException(
            status_code=404,
            detail="Produto não encontrado"
        )

    return templates.TemplateResponse(
        request=request,
        name="produtos/detalhar.html",
        context={
            "produto": produto
        }
    )


# ==========================================
# FORMULÁRIO EDITAR PRODUTO
# ==========================================
@router.get("/produtos/editar/{id_produto}")
def editar_produto(
    request: Request,
    id_produto: int,
    db: Session = Depends(get_db)
):

    produto = (
        db.query(Produto)
        .filter(
            Produto.id_produto == id_produto
        )
        .first()
    )

    if produto is None:
        raise HTTPException(
            status_code=404,
            detail="Produto não encontrado"
        )

    return templates.TemplateResponse(
        request=request,
        name="produtos/editar.html",
        context={
            "produto": produto
        }
    )


# ==========================================
# ATUALIZAR PRODUTO
# ==========================================
@router.post("/produtos/editar/{id_produto}")
def atualizar_produto(
    id_produto: int,
    nome: str = Form(...),
    quantidade_estoque: int = Form(...),
    valor_unitario: float = Form(...),
    db: Session = Depends(get_db)
):

    produto = (
        db.query(Produto)
        .filter(
            Produto.id_produto == id_produto
        )
        .first()
    )

    if produto is None:
        raise HTTPException(
            status_code=404,
            detail="Produto não encontrado"
        )

    produto.nome = nome
    produto.quantidade_estoque = quantidade_estoque
    produto.valor_unitario = valor_unitario

    db.commit()

    return RedirectResponse(
        url="/produtos",
        status_code=303
    )


# ==========================================
# EXCLUIR PRODUTO
# ==========================================
@router.get("/produtos/excluir/{id_produto}")
def excluir_produto(
    id_produto: int,
    role: str = "operador", 
    db: Session = Depends(get_db)
):
    
    if role != "admin":
        raise HTTPException(
            status_code=403,
            detail="Apenas administradores podem excluir"
        )

    produto = (
        db.query(Produto)
        .filter(
            Produto.id_produto == id_produto
        )
        .first()
    )

    if produto is None:
        raise HTTPException(
            status_code=404,
            detail="Produto não encontrado"
        )
    
    db.query(Movimentacao).filter(
        Movimentacao.id_produto == id_produto
    ).delete
    db.delete(produto)
    db.commit()

    return RedirectResponse(
        url="/produtos",
        status_code=303
    )