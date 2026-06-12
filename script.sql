-- =========================================
-- INIT.SQL - SISTEMA DE ESTOQUE
-- =========================================

DROP TABLE IF EXISTS movimentacao CASCADE;
DROP TABLE IF EXISTS usuarios CASCADE;
DROP TABLE IF EXISTS produto CASCADE;

-- =========================
-- TABELA: Produto
-- =========================
CREATE TABLE produto (
    id_produto INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    quantidade_estoque INTEGER NOT NULL,
    valor_unitario NUMERIC(10,2) NOT NULL,
    data_cadastro DATE NOT NULL DEFAULT CURRENT_DATE
);

-- =========================
-- TABELA: Usuarios
-- =========================
CREATE TABLE usuarios (
    id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    senha_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL DEFAULT 'funcionario',
    ativo BOOLEAN NOT NULL DEFAULT TRUE,
    criado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- =========================
-- TABELA: Movimentacao
-- =========================
CREATE TABLE movimentacao (
    id_movimentacao INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    tipo VARCHAR(10) NOT NULL CHECK (tipo IN ('ENTRADA', 'SAIDA')),
    quantidade INTEGER NOT NULL,
    id_produto INTEGER NOT NULL REFERENCES produto(id_produto)
);

-- Índices
CREATE INDEX idx_usuarios_email ON usuarios(email);

-- =========================
-- INSERTS: Produto
-- =========================
INSERT INTO produto (nome, quantidade_estoque, valor_unitario)
VALUES
('Parafuso M8', 100, 0.50),
('Chave Philips', 25, 18.90),
('Óleo Lubrificante', 40, 22.50);

-- =========================
-- INSERTS: Movimentacao
-- =========================
INSERT INTO movimentacao (tipo, quantidade, id_produto)
VALUES
('ENTRADA', 50, 1),
('SAIDA', 10, 1),
('SAIDA', 5, 2);

-- =========================
-- INSERTS: Usuarios
-- =========================
INSERT INTO usuarios
(nome, email, senha_hash, role)
VALUES
('Administrador', 'admin@estoque.com', 'senha_hash_admin', 'admin'),
('Funcionario', 'funcionario@estoque.com', 'senha_hash_funcionario', 'funcionario');






SELECT * FROM movimentacao