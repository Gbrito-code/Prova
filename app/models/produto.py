from sqlalchemy import Column, Integer, String, Numeric, Date
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

from app.database import Base



class Produto(Base):
    __tablename__ = "produto"

    id_produto = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100), nullable=False)
    quantidade_estoque = Column(Integer, nullable=False)
    valor_unitario = Column(Numeric(10, 2), nullable=False)
    data_cadastro = Column(Date, nullable=False, server_default=func.current_date())

    movimentacoes = relationship(
        "Movimentacao",
        back_populates="produto",
        cascade="all, delete-orphan",
        passive_deletes=True
    )