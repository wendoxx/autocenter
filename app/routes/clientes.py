from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse
from psycopg2 import errors  # noqa: F401

from app.database import execute, fetch_all
from app.schemas import ClienteIn
from app.security import cifrar_cpf, decifrar_cpf, formatar_cpf, somente_digitos, usuario_atual
from app.templating import templates

router = APIRouter()


@router.get("/clientes", response_class=HTMLResponse)
def pagina(request: Request, user=Depends(usuario_atual)):
    return templates.TemplateResponse(request, "clientes.html", {"user": user, "active": "clientes"})


@router.get("/api/clientes")
def listar(q: str = "", user=Depends(usuario_atual)):
    # O CPF está cifrado no banco: é decifrado em memória e só então filtrado.
    rows = fetch_all("SELECT id, nome, cpf_criptografado, telefone, email FROM clientes ORDER BY nome")
    termo = q.strip().lower()
    termo_d = somente_digitos(termo)
    saida = []
    for r in rows:
        cpf = decifrar_cpf(r["cpf_criptografado"]) or ""
        item = {"id": r["id"], "nome": r["nome"], "cpf": cpf, "cpf_formatado": formatar_cpf(cpf),
                "telefone": r["telefone"], "email": r["email"]}
        if termo:
            texto = f'{r["nome"]} {r["email"]} {r["telefone"]} {item["cpf_formatado"]}'.lower()
            if termo not in texto and not (termo_d and (termo_d in cpf or termo_d in somente_digitos(r["telefone"]))):
                continue
        saida.append(item)
    return saida


@router.post("/api/clientes", status_code=201)
def criar(d: ClienteIn, user=Depends(usuario_atual)):
    row = execute(
        "INSERT INTO clientes (nome, cpf_criptografado, telefone, email) "
        "VALUES (%s, %s, %s, %s) RETURNING id",
        (d.nome.strip(), cifrar_cpf(d.cpf), d.telefone.strip(), d.email.strip().lower()))
    return {"id": row["id"]}


@router.put("/api/clientes/{cliente_id}")
def atualizar(cliente_id: int, d: ClienteIn, user=Depends(usuario_atual)):
    row = execute(
        "UPDATE clientes SET nome=%s, cpf_criptografado=%s, telefone=%s, email=%s "
        "WHERE id=%s RETURNING id",
        (d.nome.strip(), cifrar_cpf(d.cpf), d.telefone.strip(), d.email.strip().lower(), cliente_id))
    if not row:
        raise HTTPException(404, "Cliente não encontrado.")
    return {"id": row["id"]}
