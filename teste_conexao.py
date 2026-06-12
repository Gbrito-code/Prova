from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

url = URL.create(
    drivername="postgresql+psycopg2",
    username="postgres",
    password="dev1t@24",
    host="localhost",
    port=5432,
    database="estoque"
)

engine = create_engine(url)

try:
    with engine.connect() as conexao:
        resultado = conexao.execute(text("SELECT version();"))

        for linha in resultado:
            print(f"Versão do PostgreSQL: {linha[0]}")

    print("Conexão realizada com sucesso!")

except Exception as erro:
    print(f"Erro ao conectar: {erro}")



from app.database import SessionLocal
from app.models.produto import Produto

db = SessionLocal()

produtos = db.query(Produto).all()

for produto in produtos:
    print(
        f"ID: {produto.id_produto} | "
        f"Nome: {produto.nome} | "
        f"Estoque: {produto.quantidade_estoque} | "
        f"Valor: R$ {produto.valor_unitario}"
    )

db.close()