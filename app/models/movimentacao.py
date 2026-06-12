from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from app.database import Base
from sqlalchemy.sql import func

class Movimentacao(Base):
    __tablename__ = "movimentacao"

    id_movimentacao = Column(Integer, primary_key=True, index=True)
    tipo = Column(String(10), nullable=False)
    quantidade = Column(Integer, nullable=False)

    id_produto = Column(
        Integer,
        ForeignKey("produto.id_produto"),
        nullable=False
    )

    produto = relationship(
        "Produto",
        back_populates="movimentacoes"
    )
    data_hora = Column(
        DateTime,
        server_default=func.current_timestamp()
    )
    
    id_usuario = Column(
    Integer,
    ForeignKey("usuarios.id")
    )

    usuario = relationship(
        "Usuario",
        back_populates="movimentacoes"
    )