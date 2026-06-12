from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
import psycopg2
from sqlalchemy.engine import URL

# Lê a URL do banco definida no .env
# Ex: "sqlite:///./estoque.db" ou "postgresql://user:senha@localhost/estoque"
DATABASE_URL = URL.create(
    drivername="postgresql+psycopg2",
    username="postgres",
    password="dev1t@24",
    host="localhost",
    port=5432,
    database="estoque"
)


engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


class Base(DeclarativeBase):
    pass

def get_db():
    db = SessionLocal()
    try:
        yield db        
    finally:
        db.close()        


