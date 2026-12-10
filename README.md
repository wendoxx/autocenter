# AutoCenter Express | Projeto Técnico SENAI-SP

Plataforma web de gestão de clientes, veículos e agendamentos.
**Stack:** FastAPI (Python) · Jinja2 + Tailwind (CDN) + JS vanilla · PostgreSQL no Supabase · deploy na Vercel.

```
api/index.py            entrypoint serverless da Vercel
app/main.py             app FastAPI + tratamento de sessão inválida
app/database.py         persistência (psycopg2, SQL explícito, SSL)
app/security.py         bcrypt, Fernet (CPF), JWT, dependência de autenticação
app/schemas.py          validações (Pydantic)
app/routes/             auth, dashboard, clientes, veiculos, agendamentos
app/templates/          login, dashboard, clientes, veiculos, agendamentos
database/init.sql       DDL + seed (colar no SQL Editor do Supabase)
scripts/gerar_seed.py   regenera o init.sql se você trocar a FERNET_KEY
```

## 1. Criar o banco no Supabase
1. Em [supabase.com](https://supabase.com) clique em **New project**, defina nome e **senha do banco** (guarde-a) e aguarde a criação.
2. Abra **SQL Editor > New query**, cole todo o conteúdo de `database/init.sql` e clique em **Run**.
3. Clique em **Connect** (topo) e copie a *connection string* do **Transaction pooler** (porta 6543, recomendada para a Vercel).
   Substitua `[YOUR-PASSWORD]` pela senha. Se ela tiver caracteres especiais, codifique-os (`@` → `%40`).

## 2. Variáveis de ambiente
Copie `.env.example` para `.env` (uso local) e configure na Vercel:

| Variável | Descrição |
|---|---|
| `DATABASE_URL` | string de conexão do Supabase |
| `FERNET_KEY` | chave que cifra os CPFs. **Use a do `.env.example`** para o seed funcionar. Se trocar, rode `FERNET_KEY=nova python scripts/gerar_seed.py` e execute o novo `init.sql` |
| `JWT_SECRET` | segredo de assinatura do JWT (gere outro para produção: `python -c "import secrets;print(secrets.token_hex(32))"`) |
| `SESSION_EXPIRE_MINUTES` | duração da sessão (padrão 15; use **1** para demonstrar) |

## 3. Publicar na Vercel
1. Envie o projeto ao GitHub (`.env` já está no `.gitignore`).
2. Na Vercel: **Add New > Project**, importe o repositório (Framework Preset: *Other*).
3. Em **Environment Variables** cadastre `DATABASE_URL`, `FERNET_KEY`, `JWT_SECRET` e `SESSION_EXPIRE_MINUTES`.
4. Clique em **Deploy**. O `vercel.json` direciona todas as rotas para `api/index.py`.
5. Para mudar o tempo de sessão depois, altere `SESSION_EXPIRE_MINUTES` e faça **Redeploy**.

## Teste local (opcional)
- Com Supabase: `pip install -r requirements.txt` e `uvicorn app.main:app --reload` (lê o `.env`).
- Com Docker (Postgres local, sem Supabase): `cp .env.example .env && docker compose up --build` → http://localhost:8000

## Credenciais iniciais (seed)
| Usuário | E-mail | Senha |
|---|---|---|
| Administrador | admin@autocenter.com | Senai@2026 |
| Ana Atendente | atendente@autocenter.com | Senai@2026 |
| Gerente Geral | gerente@autocenter.com | Senai@2026 |

## Requisitos do estudo de caso → onde estão
- **Carga inicial** (≥ 3 registros por tabela): `database/init.sql`
- **Login com erro genérico e expiração de sessão**: `routes/auth.py`, `security.usuario_atual` (JWT `exp` validado em toda requisição; contador na tela e redirecionamento com aviso "Sessão expirada")
- **CPF criptografado**: Fernet em `security.py`; no banco fica ilegível, na interface aparece como `000.000.000-00`
- **Dashboard + logout**: `dashboard.html`, `POST /logout`
- **Clientes** (filtro em tempo real, cadastro e edição com re-criptografia): `routes/clientes.py`, `clientes.html`
- **Veículos** (vínculo obrigatório validado no backend): `routes/veiculos.py`
- **Agendamentos** (INNER JOIN, `ORDER BY EXTRACT(MONTH ...)`, reagendamento, bloqueio de horário duplicado): `routes/agendamentos.py`
# autocenter-express
# autocenter
