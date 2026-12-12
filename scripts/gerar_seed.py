"""Gera database/init.sql (DDL + seed) com CPFs cifrados pela FERNET_KEY e senhas com bcrypt.
Uso: FERNET_KEY=... python scripts/gerar_seed.py
(Necessário se você trocar a FERNET_KEY: os CPFs do seed precisam ser recifrados.)"""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from app.security import cifrar_cpf, hash_senha  # noqa: E402

SENHA = "Senai@2026"
usuarios = [("Administrador", "admin@autocenter.com", "admin"), ("Ana Atendente", "atendente@autocenter.com", "usuario"),
            ("Gerente Geral", "gerente@autocenter.com", "admin")]
clientes = [("João Pereira", "52998224725", "(11) 98765-4321", "joao.pereira@email.com"),
            ("Mariana Souza", "11144477735", "(11) 97654-3210", "mariana.souza@email.com"),
            ("Carlos Almeida", "12345678909", "(19) 99876-5432", "carlos.almeida@email.com"),
            ("Maria Eduarda", "39053344705", "(11) 96543-2109", "maria.eduarda@email.com")]
veiculos = [(1, "ABC1D23", "Fiat", "Argo", 2021), (2, "BRA2E19", "Volkswagen", "Gol", 2019),
            (3, "QWE4R56", "Chevrolet", "Onix", 2022), (4, "JKL7M89", "Toyota", "Corolla", 2020)]
agend = [(1, 1, "2026-12-15 09:00", "Troca de óleo e filtros", "Agendado"),
         (2, 2, "2027-01-12 14:30", "Revisão de freios", "Agendado"),
         (3, 3, "2027-02-03 10:00", "Alinhamento e balanceamento", "Agendado"),
         (4, 4, "2027-03-20 08:30", "Revisão completa de 40.000 km", "Agendado")]

DDL = """-- AutoCenter Express | Projeto Técnico SENAI-SP
-- Cole este script inteiro no SQL Editor do Supabase e clique em RUN.
-- ATENÇÃO: recria as tabelas (apaga dados existentes).
DROP TABLE IF EXISTS agendamentos, veiculos, clientes, usuarios CASCADE;

CREATE TABLE usuarios (
    id          SERIAL PRIMARY KEY,
    nome        VARCHAR(120) NOT NULL,
    email       VARCHAR(150) UNIQUE NOT NULL,
    senha_hash  TEXT NOT NULL,           -- bcrypt (hash unidirecional)
    perfil      VARCHAR(20) NOT NULL DEFAULT 'usuario',
    CONSTRAINT usuarios_perfil_chk CHECK (perfil IN ('admin', 'usuario'))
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
"""
q = lambda s: "'" + str(s).replace("'", "''") + "'"
out = [DDL, "INSERT INTO usuarios (nome, email, senha_hash, perfil) VALUES"]
out.append(",\n".join(f"  ({q(n)}, {q(e)}, {q(hash_senha(SENHA))}, {q(pf)})" for n, e, pf in usuarios) + ";\n")
out.append("INSERT INTO clientes (nome, cpf_criptografado, telefone, email) VALUES")
out.append(",\n".join(f"  ({q(n)}, {q(cifrar_cpf(c))}, {q(t)}, {q(e)})" for n, c, t, e in clientes) + ";\n")
out.append("INSERT INTO veiculos (cliente_id, placa, marca, modelo, ano) VALUES")
out.append(",\n".join(f"  ({c}, {q(p)}, {q(m)}, {q(mo)}, {a})" for c, p, m, mo, a in veiculos) + ";\n")
out.append("INSERT INTO agendamentos (cliente_id, veiculo_id, data_hora, servico, status) VALUES")
out.append(",\n".join(f"  ({c}, {v}, {q(d)}, {q(s)}, {q(st)})" for c, v, d, s, st in agend) + ";\n")
dest = Path(__file__).resolve().parent.parent / "database" / "init.sql"
dest.write_text("\n".join(out), encoding="utf-8")
print("gerado:", dest)
