from datetime import date, datetime
from pydantic import BaseModel, Field


# LOGIN
class LoginRequest(BaseModel):
    email: str
    senha: str


class LoginResponse(BaseModel):
    access_token: str
    nome: str
    role: str


# USUÁRIO
class Usuario(BaseModel):
    id: int
    nome: str
    email: str
    role: str


# PRODUTO
class Produto(BaseModel):
    id_produto: int | None = None
    nome: str
    quantidade_estoque: int = Field(ge=0)
    valor_unitario: float = Field(ge=0)
    data_cadastro: date | None = None


# LISTA DE PRODUTOS
class ProdutoLista(BaseModel):
    items: list[Produto]
    total: int


# MOVIMENTAÇÃO
class Movimentacao(BaseModel):
    id_movimentacao: int | None = None
    tipo: str
    quantidade: int = Field(gt=0)
    id_produto: int
    id_usuario: int | None = None
    data_hora: datetime | None = None


# LISTA DE MOVIMENTAÇÕES
class MovimentacaoLista(BaseModel):
    items: list[Movimentacao]