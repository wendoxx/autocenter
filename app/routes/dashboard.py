from fastapi import APIRouter, Depends, Request
from fastapi.responses import HTMLResponse

from app.database import fetch_one
from app.security import usuario_atual
from app.templating import templates

router = APIRouter()


@router.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request, user=Depends(usuario_atual)):
    totais = fetch_one(
        "SELECT (SELECT COUNT(*) FROM clientes) AS clientes, "
        "(SELECT COUNT(*) FROM veiculos) AS veiculos, "
        "(SELECT COUNT(*) FROM agendamentos) AS agendamentos")
    return templates.TemplateResponse(
        request, "dashboard.html", {"user": user, "active": "dashboard", "totais": totais})
