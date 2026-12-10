from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse

from app.database import execute, fetch_all, fetch_one
from app.schemas import AgendamentoIn, ReagendarIn
from app.security import decifrar_cpf, formatar_cpf, usuario_atual
from app.templating import templates

router = APIRouter()

SQL_LISTA = """
SELECT a.id, a.data_hora, a.servico, a.status,
       c.nome, c.cpf_criptografado, c.telefone, c.email,
       v.placa, v.marca, v.modelo, v.ano
FROM agendamentos a
INNER JOIN clientes c ON c.id = a.cliente_id
INNER JOIN veiculos v ON v.id = a.veiculo_id
ORDER BY EXTRACT(MONTH FROM a.data_hora) ASC, a.data_hora ASC
"""


@router.get("/agendamentos", response_class=HTMLResponse)
def pagina(request: Request, user=Depends(usuario_atual)):
    itens = fetch_all(SQL_LISTA)
    for i in itens:
        i["cpf"] = formatar_cpf(decifrar_cpf(i["cpf_criptografado"]) or "")
    clientes = fetch_all("SELECT id, nome FROM clientes ORDER BY nome")
    veiculos = fetch_all("SELECT id, cliente_id, placa, marca, modelo FROM veiculos ORDER BY placa")
    return templates.TemplateResponse(
        request, "agendamentos.html",
        {"user": user, "active": "agendamentos", "itens": itens, "clientes": clientes, "veiculos": veiculos})


def _horario_livre(data_hora, ignorar_id=0):
    return not fetch_one(
        "SELECT 1 FROM agendamentos WHERE data_hora = %s AND status <> 'Cancelado' AND id <> %s",
        (data_hora, ignorar_id))


@router.post("/api/agendamentos", status_code=201)
def criar(d: AgendamentoIn, user=Depends(usuario_atual)):
    if not fetch_one("SELECT 1 FROM veiculos WHERE id = %s AND cliente_id = %s", (d.veiculo_id, d.cliente_id)):
        raise HTTPException(400, "O veículo informado não pertence ao cliente selecionado.")
    if not _horario_livre(d.data_hora):
        raise HTTPException(409, "Já existe um agendamento neste horário.")
    row = execute(
        "INSERT INTO agendamentos (cliente_id, veiculo_id, data_hora, servico) "
        "VALUES (%s, %s, %s, %s) RETURNING id",
        (d.cliente_id, d.veiculo_id, d.data_hora, d.servico.strip()))
    return {"id": row["id"]}


@router.put("/api/agendamentos/{ag_id}/reagendar")
def reagendar(ag_id: int, d: ReagendarIn, user=Depends(usuario_atual)):
    if not _horario_livre(d.data_hora, ag_id):
        raise HTTPException(409, "Já existe um agendamento neste horário.")
    row = execute(
        "UPDATE agendamentos SET data_hora = %s, status = 'Reagendado' WHERE id = %s RETURNING id",
        (d.data_hora, ag_id))
    if not row:
        raise HTTPException(404, "Agendamento não encontrado.")
    return {"id": row["id"]}
