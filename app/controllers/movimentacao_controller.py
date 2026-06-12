from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.movimentacao import Movimentacao
from app.models.produto import Produto
from app.schemas import MovimentacaoCreate, MovimentacaoResponse, MovimentacaoListResponse
from app.auth import get_current_user
from app.models.usuario import Usuario

router = APIRouter(prefix="/movimentacoes", tags=["movimentacoes"])


# ==========================================
# LISTAR HISTÓRICO DE MOVIMENTAÇÕES
# ==========================================
@router.get("", response_model=MovimentacaoListResponse)
def listar_movimentacoes(
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Retorna a lista completa de movimentações para consulta rápida.
    Apenas usuários autenticados podem consultar.
    """
    movimentacoes = (
        db.query(Movimentacao)
        .order_by(Movimentacao.data_hora.desc())
        .all()
    )
    return {"items": movimentacoes}


# ==========================================
# REGISTRAR NOVA MOVIMENTAÇÃO (COM VALIDAÇÃO)
# ==========================================
@router.post("", response_model=MovimentacaoResponse, status_code=status.HTTP_201_CREATED)
def criar_movimentacao(
    movimentacao_in: MovimentacaoCreate,
    db: Session = Depends(get_db),
    current_user: Usuario = Depends(get_current_user)
):
    """
    Registra uma nova movimentação do tipo ENTRADA ou SAIDA.
    Valida a quantidade de estoque disponível para saídas.
    Salva o ID do usuário logado que realizou a ação.
    """
    produto = db.query(Produto).filter(Produto.id_produto == movimentacao_in.id_produto).first()
    if not produto:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Produto não encontrado."
        )

    tipo = movimentacao_in.tipo.upper()
    if tipo not in ["ENTRADA", "SAIDA"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tipo de movimentação inválido. Deve ser 'ENTRADA' ou 'SAIDA'."
        )

    # Validação de estoque para saídas
    if tipo == "SAIDA":
        if movimentacao_in.quantidade > produto.quantidade_estoque:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Saída não permitida: estoque insuficiente. Disponível: {produto.quantidade_estoque}. Solicitado: {movimentacao_in.quantidade}."
            )
        produto.quantidade_estoque -= movimentacao_in.quantidade
    elif tipo == "ENTRADA":
        produto.quantidade_estoque += movimentacao_in.quantidade

    # Gravar registro da movimentação
    movimentacao = Movimentacao(
        tipo=tipo,
        quantidade=movimentacao_in.quantidade,
        id_produto=movimentacao_in.id_produto,
        id_usuario=current_user.id
    )

    db.add(movimentacao)
    db.commit()
    db.refresh(movimentacao)

    return movimentacao