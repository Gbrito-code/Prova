from datetime import date, datetime
from pydantic import BaseModel, Field, ConfigDict


class LoginResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    access_token: str
    token_type: str = "bearer"
    role: str
    nome: str


class LoginRequest(BaseModel):
    email: str
    senha: str


class UsuarioResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nome: str
    email: str
    role: str


class ProdutoCreate(BaseModel):
    nome: str
    quantidade_estoque: int = Field(ge=0)
    valor_unitario: float = Field(ge=0)


class ProdutoUpdate(BaseModel):
    nome: str
    quantidade_estoque: int = Field(ge=0)
    valor_unitario: float = Field(ge=0)


class ProdutoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id_produto: int
    nome: str
    quantidade_estoque: int
    valor_unitario: float
    data_cadastro: date


class ProdutoListResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    items: list[ProdutoResponse]
    total: int
    pagina: int
    limite: int


class MovimentacaoCreate(BaseModel):
    tipo: str
    quantidade: int = Field(gt=0)
    id_produto: int


class MovimentacaoResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id_movimentacao: int
    tipo: str
    quantidade: int
    id_produto: int
    id_usuario: int | None
    data_hora: datetime | None


class MovimentacaoListResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    items: list[MovimentacaoResponse]
