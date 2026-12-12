-- AutoCenter Express | Projeto Técnico SENAI-SP
-- Cole este script inteiro no SQL Editor do Supabase e clique em RUN.
-- ATENÇÃO: recria as tabelas (apaga dados existentes).
DROP TABLE IF EXISTS agendamentos, veiculos, clientes, usuarios CASCADE;

CREATE TABLE usuarios (
    id          SERIAL PRIMARY KEY,
    nome        VARCHAR(120) NOT NULL,
    email       VARCHAR(150) UNIQUE NOT NULL,
    senha_hash  TEXT NOT NULL,           -- bcrypt (hash unidirecional)
    perfil      VARCHAR(20) NOT NULL DEFAULT 'atendente' CHECK (perfil IN ('admin', 'atendente'))
);

CREATE TABLE clientes (
    id                 SERIAL PRIMARY KEY,
    nome               VARCHAR(120) NOT NULL,
    cpf_criptografado  TEXT NOT NULL,    -- Fernet (AES-128-CBC + HMAC), ilegível no banco
    telefone           VARCHAR(20) NOT NULL,
    email              VARCHAR(150) NOT NULL
);

CREATE TABLE veiculos (
    id          SERIAL PRIMARY KEY,
    cliente_id  INT NOT NULL REFERENCES clientes(id) ON DELETE RESTRICT,
    placa       VARCHAR(10) UNIQUE NOT NULL,
    marca       VARCHAR(60) NOT NULL,
    modelo      VARCHAR(80) NOT NULL,
    ano         INT NOT NULL
);

CREATE TABLE agendamentos (
    id          SERIAL PRIMARY KEY,
    cliente_id  INT NOT NULL REFERENCES clientes(id) ON DELETE RESTRICT,
    veiculo_id  INT NOT NULL REFERENCES veiculos(id) ON DELETE RESTRICT,
    data_hora   TIMESTAMP NOT NULL,
    servico     VARCHAR(150) NOT NULL,
    status      VARCHAR(30) NOT NULL DEFAULT 'Agendado'
);

-- Carga inicial (seed)

INSERT INTO usuarios (nome, email, senha_hash, perfil) VALUES
  ('Administrador', 'admin@autocenter.com', '$2b$12$oD4tEePmH1vbSPQw5Zt.s.vh271Tnd8zufz91s31DzpspwGpaXyoK', 'admin'),
  ('Ana Atendente', 'atendente@autocenter.com', '$2b$12$aSvk1UCmg9RIT4ksJ74PFeXsNI7Bs4xHnuoLpzqGQbV56xv3.gBxC', 'atendente'),
  ('Gerente Geral', 'gerente@autocenter.com', '$2b$12$RiKCZF/y3HdRNBzINADpmOqiVy4Ody7vm8xIMOuOtI85u8gtYKqpC', 'admin');

INSERT INTO clientes (nome, cpf_criptografado, telefone, email) VALUES
  ('João Pereira', 'gAAAAABrHKDMd9KeAcENkkpFqq7z4_nqcEUthuSTl5dgEsvrUAqfl90yXPELM8wAG63Loc65W9qFdJ-X0DUGKRPrDiUt91cZOQ==', '(11) 98765-4321', 'joao.pereira@email.com'),
  ('Mariana Souza', 'gAAAAABrHKDMrkxVTF0AxphmISY4JTUx2czFntFQZNVkbG7y6rhc-Tsk-IJeRguiNMOx7_jZedNv3-2hOcpY1uzDMW4Vc2LCFA==', '(11) 97654-3210', 'mariana.souza@email.com'),
  ('Carlos Almeida', 'gAAAAABrHKDMn8yxakGnsc7Bau0RCv_fvrgUlMuElIvQXY1vmrnKcHJY9t38o8H5-CayKkXLvqNCPdNzG5fLWumpbkGsMZj5ow==', '(19) 99876-5432', 'carlos.almeida@email.com'),
  ('Fernanda Lima', 'gAAAAABrHKDMwrLiYKkxeR4sfiQC6WKZtmtHQHs_Ahb3yxO6ej2htJSTr7MzxSxtJLTl5QYeyJV8E9xKFoG--9kZTlaM-97aPA==', '(11) 96543-2109', 'fernanda.lima@email.com');

INSERT INTO veiculos (cliente_id, placa, marca, modelo, ano) VALUES
  (1, 'ABC1D23', 'Fiat', 'Argo', 2021),
  (2, 'BRA2E19', 'Volkswagen', 'Gol', 2019),
  (3, 'QWE4R56', 'Chevrolet', 'Onix', 2022),
  (4, 'JKL7M89', 'Toyota', 'Corolla', 2020);

INSERT INTO agendamentos (cliente_id, veiculo_id, data_hora, servico, status) VALUES
  (1, 1, '2026-12-15 09:00', 'Troca de óleo e filtros', 'Agendado'),
  (2, 2, '2027-01-12 14:30', 'Revisão de freios', 'Agendado'),
  (3, 3, '2027-02-03 10:00', 'Alinhamento e balanceamento', 'Agendado'),
  (4, 4, '2027-03-20 08:30', 'Revisão completa de 40.000 km', 'Agendado');