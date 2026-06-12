from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base


class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False, index=True)
    senha_hash = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False, server_default="operador")
    ativo = Column(Boolean, nullable=False, server_default="true")
    criado_em = Column(
        DateTime,
        nullable=False,
        server_default=func.current_timestamp()
    )

    movimentacoes = relationship("Movimentacao")