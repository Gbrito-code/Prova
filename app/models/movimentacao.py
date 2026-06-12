from sqlalchemy import Column, DateTime, ForeignKey, Integer, String
from sqlalchemy.sql import func

from app.database import Base


class Movimentacao(Base):
    __tablename__ = "movimentacao"

    id_movimentacao = Column(Integer, primary_key=True, index=True)
    tipo = Column(String(10), nullable=False)
    quantidade = Column(Integer, nullable=False)
    id_produto = Column(Integer, ForeignKey("produto.id_produto"), nullable=False)
    id_usuario = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    data_hora = Column(DateTime, nullable=False, server_default=func.now())
