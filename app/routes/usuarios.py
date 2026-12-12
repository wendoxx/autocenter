"""Gestão de contas de funcionários: exclusivo do perfil admin."""
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from psycopg2 import errors
from pydantic import BaseModel, Field, field_validator

from app.database import execute, fetch_all
from app.security import hash_senha, somente_admin, usuario_atual
from app.templating import templates

router = APIRouter()
PERFIS = ("admin", "atendente")


class UsuarioIn(BaseModel):
    nome: str = Field(min_length=3, max_length=120)
    email: str = Field(max_length=150, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    senha: str = Field(min_length=8, max_length=64)
    perfil: str

    @field_validator("perfil")
    @classmethod
    def _perfil(cls, v):
        if v not in PERFIS:
            raise ValueError("Perfil inválido.")
        return v


@router.get("/usuarios", response_class=HTMLResponse)
def pagina(request: Request, user=Depends(usuario_atual)):
    try:
        somente_admin(user)
    except HTTPException:  # quem não é admin volta ao painel
        return RedirectResponse("/dashboard", status_code=303)
    lista = fetch_all("SELECT id, nome, email, perfil FROM usuarios ORDER BY nome")
    return templates.TemplateResponse(
        request, "usuarios.html", {"user": user, "active": "usuarios", "usuarios": lista})


@router.post("/api/usuarios", status_code=201)
def criar(d: UsuarioIn, admin=Depends(somente_admin)):
    try:
        row = execute(
            "INSERT INTO usuarios (nome, email, senha_hash, perfil) VALUES (%s, %s, %s, %s) RETURNING id",
            (d.nome.strip(), d.email.strip().lower(), hash_senha(d.senha), d.perfil))
    except errors.UniqueViolation:
        raise HTTPException(409, "Já existe uma conta com este e-mail.")
    return {"id": row["id"]}
