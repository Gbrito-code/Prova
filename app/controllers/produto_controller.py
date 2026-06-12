from datetime import date
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.produto import Produto
from app.schemas import ProdutoCreate, ProdutoUpdate, ProdutoResponse, ProdutoListResponse
from app.auth import get_current_user, RoleChecker
from app.models.usuario import Usuario
from app.models.movimentacao import Movimentacao

router = APIRouter(prefix="/produtos", tags=["produtos"])


# ==========================================
# LISTAR PRODUTOS (PAGINADO E FILTRADO)
# ==========================================
@router.get("", response_model=ProdutoListResponse)
def listar_produtos(
    nome: str | None = None,
    data_cadastro: date | None = None,
    pagina: int = 1,
    limite: int = 10,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Lista produtos com paginação e filtros por nome (ILIKE) e data_cadastro.
    Apenas usuários autenticados (qualquer role) podem acessar.
    """
    if pagina < 1:
        pagina = 1
    if limite < 1:
        limite = 10

    consulta = db.query(Produto)

    if nome:
        consulta = consulta.filter(
            Produto.nome.ilike(f"%{nome}%")
        )

    if data_cadastro:
        consulta = consulta.filter(
            Produto.data_cadastro == data_cadastro
        )

    total = consulta.count()

    produtos = (
        consulta
        .order_by(Produto.id_produto.asc())
        .offset((pagina - 1) * limite)
        .limit(limite)
        .all()
    )

    return {
        "items": produtos,
        "total": total,
        "pagina": pagina,
        "limite": limite
    }


# ==========================================
# OBTER PRODUTO POR ID
# ==========================================
@router.get("/{id_produto}", response_model=ProdutoResponse)
def obter_produto(
    id_produto: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Retorna os detalhes de um produto específico.
    Apenas usuários autenticados podem acessar.
    """
    produto = db.query(Produto).filter(Produto.id_produto == id_produto).first()
    if not produto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Produto não encontrado."
        )
    return produto


# ==========================================
# INSERIR NOVO PRODUTO
# ==========================================
@router.post("", response_model=ProdutoResponse, status_code=status.HTTP_201_CREATED)
def criar_produto(
    produto_in: ProdutoCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(RoleChecker(["admin", "funcionario"]))
):
    """
    Cria um novo produto.
    Permitido para: admin, funcionario.
    """
    produto = Produto(
        nome=produto_in.nome,
        quantidade_estoque=produto_in.quantidade_estoque,
        valor_unitario=produto_in.valor_unitario
    )
    db.add(produto)
    db.commit()
    db.refresh(produto)
    return produto


# ==========================================
# ATUALIZAR PRODUTO
# ==========================================
@router.put("/{id_produto}", response_model=ProdutoResponse)
def atualizar_produto(
    id_produto: int,
    produto_in: ProdutoUpdate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(RoleChecker(["admin", "funcionario"]))
):
    """
    Atualiza dados de um produto existente.
    Permitido para: admin, funcionario.
    """
    produto = db.query(Produto).filter(Produto.id_produto == id_produto).first()
    if not produto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Produto não encontrado."
        )
    
    produto.nome = produto_in.nome
    produto.quantidade_estoque = produto_in.quantidade_estoque
    produto.valor_unitario = produto_in.valor_unitario
    
    db.commit()
    db.refresh(produto)
    return produto


# ==========================================
# DELETAR PRODUTO (RESTRITO AO ADMIN)
# ==========================================
@router.delete("/{id_produto}", status_code=status.HTTP_204_NO_CONTENT)
def deletar_produto(
    id_produto: int,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(RoleChecker(["admin"]))
):
    """
    Exclui um produto do banco de dados.
    Permitido apenas para: admin.
    Retorna 403 Forbidden para funcionario (tratado pelo RoleChecker).
    """
    produto = db.query(Produto).filter(Produto.id_produto == id_produto).first()
    if not produto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Produto não encontrado."
        )
    
    db.query(Movimentacao).filter(Movimentacao.id_produto == id_produto).delete()
    db.delete(produto)
    db.commit()
    return None