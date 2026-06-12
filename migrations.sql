BEGIN;


  ADD COLUMN IF NOT EXISTS id_usuario INTEGER;

ALTER TABLE movimentacao
  ADD COLUMN IF NOT EXISTS data_hora TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP;


DO $$
DECLARE
  first_user_id INTEGER;
BEGIN
  SELECT id INTO first_user_id FROM usuarios ORDER BY id LIMIT 1;

  IF first_user_id IS NULL THEN
    RAISE NOTICE 'Nenhum usuário encontrado em usuarios. A coluna id_usuario foi criada como NULLABLE. Crie um usuário e execute a parte final desta migração manualmente para aplicar NOT NULL e FK.';
  ELSE

    UPDATE movimentacao SET id_usuario = first_user_id WHERE id_usuario IS NULL;

    
    ALTER TABLE movimentacao ALTER COLUMN id_usuario SET NOT NULL;

    
    BEGIN
      ALTER TABLE movimentacao
        ADD CONSTRAINT fk_movimentacao_usuario
        FOREIGN KEY (id_usuario) REFERENCES usuarios(id) ON DELETE CASCADE;
    EXCEPTION WHEN duplicate_object THEN
      
      NULL;
    END;
  END IF;
END$$;

COMMIT;