-- Migração segura para adicionar colunas faltantes em movimentacao
-- 1) adiciona colunas (sem NOT NULL/DEFAULT que possam quebrar)
-- 2) popula id_usuario com o primeiro usuário existente (se houver)
-- 3) aplica NOT NULL e adiciona FK somente quando possível

BEGIN;

-- 1) adicionar colunas se não existirem (id_usuario inicialmente NULLable)
ALTER TABLE movimentacao
  ADD COLUMN IF NOT EXISTS id_usuario INTEGER;

ALTER TABLE movimentacao
  ADD COLUMN IF NOT EXISTS data_hora TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP;

-- 2) tentar popular id_usuario a partir de um usuário existente
DO $$
DECLARE
  first_user_id INTEGER;
BEGIN
  SELECT id INTO first_user_id FROM usuarios ORDER BY id LIMIT 1;

  IF first_user_id IS NULL THEN
    RAISE NOTICE 'Nenhum usuário encontrado em usuarios. A coluna id_usuario foi criada como NULLABLE. Crie um usuário e execute a parte final desta migração manualmente para aplicar NOT NULL e FK.';
  ELSE
    -- Atualiza linhas existentes que estejam com id_usuario NULL
    UPDATE movimentacao SET id_usuario = first_user_id WHERE id_usuario IS NULL;

    -- 3) aplicar NOT NULL e criar constraint FK
    ALTER TABLE movimentacao ALTER COLUMN id_usuario SET NOT NULL;

    -- Adiciona a constraint se ainda não existir
    BEGIN
      ALTER TABLE movimentacao
        ADD CONSTRAINT fk_movimentacao_usuario
        FOREIGN KEY (id_usuario) REFERENCES usuarios(id) ON DELETE CASCADE;
    EXCEPTION WHEN duplicate_object THEN
      -- constraint já existe; ignora
      NULL;
    END;
  END IF;
END$$;

COMMIT;

-- Se a migração não aplicou o NOT NULL/PK porque não havia usuários,
-- após criar um usuário você pode executar manualmente as duas últimas linhas:
--
-- UPDATE movimentacao SET id_usuario = (SELECT id FROM usuarios ORDER BY id LIMIT 1) WHERE id_usuario IS NULL;
-- ALTER TABLE movimentacao ALTER COLUMN id_usuario SET NOT NULL;
-- ALTER TABLE movimentacao ADD CONSTRAINT fk_movimentacao_usuario FOREIGN KEY (id_usuario) REFERENCES usuarios(id) ON DELETE CASCADE;
