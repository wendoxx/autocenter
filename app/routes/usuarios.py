"""Gestão de contas de funcionários: exclusivo do perfil admin."""
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from psycopg2 import errors
from pydantic import BaseModel, Field, field_validator

from app.database import execute, fetch_all, fetch_one
from app.security import hash_senha, somente_admin, usuario_atual
from app.templating import templates

router = APIRouter()
PERFIS = ("admin", "atendente")
EMAIL_RE = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
MSG_ULTIMO_ADMIN = "É preciso manter ao menos um administrador."


class UsuarioEdit(BaseModel):
    nome: str = Field(min_length=3, max_length=120)
    email: str = Field(max_length=150, pattern=EMAIL_RE)
    perfil: str
    senha: Optional[str] = None  # vazio = manter a senha atual

    @field_validator("perfil")
    @classmethod
    def _perfil(cls, v):
        if v not in PERFIS:
            raise ValueError("Perfil inválido.")
        return v

    @field_validator("senha")
    @classmethod
    def _senha(cls, v):
        if not v:
            return None
        if not 8 <= len(v) <= 64:
            raise ValueError("A senha deve ter entre 8 e 64 caracteres.")
        return v


class UsuarioIn(UsuarioEdit):
    senha: str = Field(min_length=8, max_length=64)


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


@router.put("/api/usuarios/{uid}")
def atualizar(uid: int, d: UsuarioEdit, admin=Depends(somente_admin)):
    alvo = fetch_one("SELECT perfil FROM usuarios WHERE id = %s", (uid,))
    if not alvo:
        raise HTTPException(404, "Usuário não encontrado.")
    if uid == admin["id"] and d.perfil != alvo["perfil"]:
        raise HTTPException(400, "Você não pode alterar o próprio perfil.")
    campos = "nome = %s, email = %s, perfil = %s"
    params = [d.nome.strip(), d.email.strip().lower(), d.perfil]
    if d.senha:
        campos += ", senha_hash = %s"
        params.append(hash_senha(d.senha))
    try:
        # a condição final impede rebaixar o último administrador (decidido de forma atômica no UPDATE)
        row = execute(
            f"UPDATE usuarios SET {campos} WHERE id = %s AND (%s = 'admin' OR perfil <> 'admin' "
            "OR (SELECT COUNT(*) FROM usuarios WHERE perfil = 'admin') > 1) RETURNING id",
            (*params, uid, d.perfil))
    except errors.UniqueViolation:
        raise HTTPException(409, "Já existe uma conta com este e-mail.")
    if not row:
        raise HTTPException(409, MSG_ULTIMO_ADMIN)
    return {"id": row["id"]}


@router.delete("/api/usuarios/{uid}")
def excluir(uid: int, admin=Depends(somente_admin)):
    if uid == admin["id"]:
        raise HTTPException(400, "Você não pode excluir a própria conta.")
    row = execute(
        "DELETE FROM usuarios WHERE id = %s AND (perfil <> 'admin' "
        "OR (SELECT COUNT(*) FROM usuarios WHERE perfil = 'admin') > 1) RETURNING id", (uid,))
    if not row:
        if not fetch_one("SELECT 1 FROM usuarios WHERE id = %s", (uid,)):
            raise HTTPException(404, "Usuário não encontrado.")
        raise HTTPException(409, MSG_ULTIMO_ADMIN)
    return {"id": row["id"]}
