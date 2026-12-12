-- Execute UMA vez no SQL Editor do Supabase (mantém os dados existentes).
ALTER TABLE usuarios ADD COLUMN perfil VARCHAR(20) NOT NULL DEFAULT 'atendente';
ALTER TABLE usuarios ADD CONSTRAINT usuarios_perfil_chk CHECK (perfil IN ('admin', 'atendente'));
UPDATE usuarios SET perfil = 'admin' WHERE email IN ('admin@autocenter.com', 'gerente@autocenter.com');
