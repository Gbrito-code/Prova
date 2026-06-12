from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class BaseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# =========================
# Autenticação
# =========================

class LoginRequest(BaseModel):
    email: str
    senha: str


class LoginResponse(BaseSchema):
    access_token: str
    token_type: str = "bearer"
    role: str
    nome: str


# =========================
# Usuários
# =========================

class UsuarioResponse(BaseSchema):
    id: int
    nome: str
    email: str
    role: str


# =========================
# Produtos
# =========================

class ProdutoCreate(BaseModel):
    nome: str
    quantidade_estoque: int = Field(ge=0)
    valor_unitario: float = Field(ge=0)


class ProdutoUpdate(BaseModel):
    nome: str
    quantidade_estoque: int = Field(ge=0)
    valor_unitario: float = Field(ge=0)


class ProdutoResponse(BaseSchema):
    id_produto: int
    nome: str
    quantidade_estoque: int
    valor_unitario: float
    data_cadastro: date


class ProdutoListResponse(BaseSchema):
    items: list[ProdutoResponse]
    total: int
    pagina: int
    limite: int


# =========================
# Movimentações
# =========================

class MovimentacaoCreate(BaseModel):
    tipo: str
    quantidade: int = Field(gt=0)
    id_produto: int


class MovimentacaoResponse(BaseSchema):
    id_movimentacao: int
    tipo: str
    quantidade: int
    id_produto: int
    id_usuario: int | None
    data_hora: datetime | None


class MovimentacaoListResponse(BaseSchema):
    items: list[MovimentacaoResponse]