from fastapi import APIRouter, Depends, Request, Form, HTTPException
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.movimentacao import Movimentacao
from app.models.produto import Produto

router = APIRouter()

templates = Jinja2Templates(directory="app/templates")



# LISTAR MOVIMENTAÇÕES
@router.get("/movimentacoes")
def listar_movimentacoes(
    request: Request,
    db: Session = Depends(get_db)
):

    movimentacoes = (
        db.query(Movimentacao)
        .all()
    )

    return templates.TemplateResponse(
        request=request,
        name="movimentacoes/listar.html",
        context={
            "movimentacoes": movimentacoes
        }
    )



# FORMULÁRIO NOVA MOVIMENTAÇÃO
@router.get("/movimentacoes/nova")
def formulario_movimentacao(
    request: Request,
    db: Session = Depends(get_db)
):

    produtos = (
        db.query(Produto)
        .all()
    )

    return templates.TemplateResponse(
        request=request,
        name="movimentacoes/nova.html",
        context={
            "produtos": produtos
        }
    )


# SALVAR MOVIMENTAÇÃO
@router.post("/movimentacoes/nova")
def salvar_movimentacao(
    request: Request,
    tipo: str = Form(...),
    quantidade: int = Form(...),
    id_produto: int = Form(...),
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

    tipo = tipo.upper()

    if tipo not in ["ENTRADA", "SAIDA"]:
        raise HTTPException(
            status_code=400,
            detail="Tipo inválido"
        )

    # Entrada de estoque
    if tipo == "ENTRADA":
        produto.quantidade_estoque += quantidade

    # Saída de estoque
    if tipo == "SAIDA":

        if quantidade > produto.quantidade_estoque:

            return templates.TemplateResponse(
                request=request,
                name="error.html",
                context={
                    "mensagem": (
                        f"Saída não permitida: estoque insuficiente. "
                        f"Disponível: {produto.quantidade_estoque}. "
                        f"Solicitado: {quantidade}"
                    )
                }
            )

        produto.quantidade_estoque -= quantidade

    movimentacao = Movimentacao(
        tipo=tipo,
        quantidade=quantidade,
        id_produto=id_produto,
        id_usuario=1
    )

    db.add(movimentacao)
    db.commit()

    return RedirectResponse(
        url="/movimentacoes",
        status_code=303
    )



# DETALHAR MOVIMENTAÇÃO
@router.get("/movimentacoes/{id_movimentacao}")
def detalhar_movimentacao(
    request: Request,
    id_movimentacao: int,
    db: Session = Depends(get_db)
):

    movimentacao = (
        db.query(Movimentacao)
        .filter(
            Movimentacao.id_movimentacao == id_movimentacao
        )
        .first()
    )

    if movimentacao is None:
        raise HTTPException(
            status_code=404,
            detail="Movimentação não encontrada"
        )

    return templates.TemplateResponse(
        request=request,
        name="movimentacoes/detalhar.html",
        context={
            "movimentacao": movimentacao
        }
    )


# EXCLUIR MOVIMENTAÇÃO
@router.get("/movimentacoes/excluir/{id_movimentacao}")
def excluir_movimentacao(
    id_movimentacao: int,
    role: str = "operador",
    db: Session = Depends(get_db)
):

    if role != "admin":
        raise HTTPException(
            status_code=403,
            detail=(
                "Apenas administradores podem excluir"
            )
        )

    movimentacao = (
        db.query(Movimentacao)
        .filter(
            Movimentacao.id_movimentacao
            == id_movimentacao
        )
        .first()
    )

    if movimentacao is None:
        raise HTTPException(
            status_code=404,
            detail=(
                "Movimentação não encontrada"
            )
        )

    db.delete(movimentacao)
    db.commit()

    return RedirectResponse(
        url="/movimentacoes",
        status_code=303
    )