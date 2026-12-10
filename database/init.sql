-- AutoCenter Express | Projeto Técnico SENAI-SP
-- Cole este script inteiro no SQL Editor do Supabase e clique em RUN.
-- ATENÇÃO: recria as tabelas (apaga dados existentes).
DROP TABLE IF EXISTS agendamentos, veiculos, clientes, usuarios CASCADE;

CREATE TABLE usuarios (
    id          SERIAL PRIMARY KEY,
    nome        VARCHAR(120) NOT NULL,
    email       VARCHAR(150) UNIQUE NOT NULL,
    senha_hash  TEXT NOT NULL            -- bcrypt (hash unidirecional)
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

INSERT INTO usuarios (nome, email, senha_hash) VALUES
  ('Administrador', 'admin@autocenter.com', '$2b$12$SKrnN5uZ.3jQtCu4bTbsy.o8b/CnNmYOL/ls5smQQIZhpye9M3RTi'),
  ('Ana Atendente', 'atendente@autocenter.com', '$2b$12$DU35oWh3bV05AExkU/kcGOY2mUCykviTOnrvIStRu7S/.g4rFR1Mi'),
  ('Gerente Geral', 'gerente@autocenter.com', '$2b$12$nP4L9xRha68cHAg.52aa5ex05Hctplr.PxJq.ThN3W5ZlbRlI23cK');

INSERT INTO clientes (nome, cpf_criptografado, telefone, email) VALUES
  ('João Pereira', 'gAAAAABrGImg8kLHPLz0eLwF_cugCZ8MTKu3ScDZXpGzEIwYNcUHN_AeQ6g3sYOYUAvrd8l75UcDhrY9N9b4vVTsb76XdI1p4w==', '(11) 98765-4321', 'joao.pereira@email.com'),
  ('Mariana Souza', 'gAAAAABrGImgFjG7U11SWOKBWooUko2qHj34ALX923-ZpUS4VouoVxi0j6jEjm3k2bMhEO4BM2s7S-yeQCr95wE1LHodxALJ7w==', '(11) 97654-3210', 'mariana.souza@email.com'),
  ('Carlos Almeida', 'gAAAAABrGImguAhD4-KJCq5L5I1R9XjFjY0E9bjedxM8gyIEZ-yxDNdoeCV6Cv8Gb27TAIjeMP3OXIOmnrE8ya6aEb4JkScPgg==', '(19) 99876-5432', 'carlos.almeida@email.com'),
  ('Fernanda Lima', 'gAAAAABrGImgVZZWq9rBF_6D7aNqxY-YjEKewgq8IrzfjgU6pRna6NLEq4IbJRoaRZa6goxgna_WxRa95zsUzqnkPYfq2rMdyg==', '(11) 96543-2109', 'fernanda.lima@email.com');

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
