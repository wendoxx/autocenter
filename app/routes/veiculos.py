from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse
from psycopg2 import errors

from app.database import execute, fetch_all, fetch_one
from app.schemas import VeiculoIn
from app.security import usuario_atual
from app.templating import templates

router = APIRouter()


@router.get("/veiculos", response_class=HTMLResponse)
def pagina(request: Request, user=Depends(usuario_atual)):
    veiculos = fetch_all(
        "SELECT v.id, v.placa, v.marca, v.modelo, v.ano, c.nome AS proprietario "
        "FROM veiculos v INNER JOIN clientes c ON c.id = v.cliente_id ORDER BY v.placa")
    clientes = fetch_all("SELECT id, nome FROM clientes ORDER BY nome")
    return templates.TemplateResponse(
        request, "veiculos.html",
        {"user": user, "active": "veiculos", "veiculos": veiculos, "clientes": clientes})


@router.post("/api/veiculos", status_code=201)
def criar(d: VeiculoIn, user=Depends(usuario_atual)):
    # vínculo obrigatório validado também no backend
    if not fetch_one("SELECT 1 FROM clientes WHERE id = %s", (d.cliente_id,)):
        raise HTTPException(400, "Cliente inexistente: o veículo deve ser vinculado a um cliente cadastrado.")
    try:
        row = execute(
            "INSERT INTO veiculos (cliente_id, placa, marca, modelo, ano) "
            "VALUES (%s, %s, %s, %s, %s) RETURNING id",
            (d.cliente_id, d.placa, d.marca.strip(), d.modelo.strip(), d.ano))
    except errors.UniqueViolation:
        raise HTTPException(409, "Já existe um veículo com esta placa.")
    return {"id": row["id"]}
