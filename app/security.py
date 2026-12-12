"""Camada de segurança: bcrypt (senha), Fernet (CPF), JWT (sessão com expiração)."""
import os
from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from cryptography.fernet import Fernet, InvalidToken
from fastapi import Depends, HTTPException, Request

from app.database import fetch_one

COOKIE_NAME = "access_token"
ALGORITHM = "HS256"


def session_minutes() -> int:
    return int(os.getenv("SESSION_EXPIRE_MINUTES", "15"))


# ---------- senha (bcrypt, hash unidirecional) ----------
def hash_senha(senha: str) -> str:
    return bcrypt.hashpw(senha.encode(), bcrypt.gensalt()).decode()


_DUMMY_HASH = hash_senha("senha-fantasma")


def verificar_senha(senha: str, senha_hash: str) -> bool:
    try:
        return bcrypt.checkpw(senha.encode(), senha_hash.encode())
    except ValueError:
        return False


# ---------- CPF (Fernet / AES) ----------
def _fernet() -> Fernet:
    return Fernet(os.environ["FERNET_KEY"].encode())


def cifrar_cpf(cpf_digitos: str) -> str:
    return _fernet().encrypt(cpf_digitos.encode()).decode()


def decifrar_cpf(token: str):
    try:
        return _fernet().decrypt(token.encode()).decode()
    except InvalidToken:
        return None


def somente_digitos(texto: str) -> str:
    return "".join(c for c in (texto or "") if c.isdigit())


def cpf_valido(d: str) -> bool:
    if len(d) != 11 or d == d[0] * 11:
        return False
    for n in (9, 10):
        soma = sum(int(d[i]) * (n + 1 - i) for i in range(n))
        if int(d[n]) != (soma * 10 % 11) % 10:
            return False
    return True


def formatar_cpf(d: str) -> str:
    return f"{d[:3]}.{d[3:6]}.{d[6:9]}-{d[9:]}" if d and len(d) == 11 else (d or "")


# ---------- JWT ----------
def criar_token(user: dict) -> str:
    exp = datetime.now(timezone.utc) + timedelta(minutes=session_minutes())
    payload = {"sub": str(user["id"]), "nome": user["nome"], "email": user["email"],
               "perfil": user.get("perfil", "atendente"), "exp": exp}
    return jwt.encode(payload, os.environ["JWT_SECRET"], algorithm=ALGORITHM)


class AuthRedirect(Exception):
    def __init__(self, expired: bool = False):
        self.expired = expired


def usuario_atual(request: Request) -> dict:
    """Dependência: valida o JWT (assinatura + exp) em TODA requisição protegida."""
    token = request.cookies.get(COOKIE_NAME)
    if not token:
        raise AuthRedirect(False)
    try:
        p = jwt.decode(token, os.environ["JWT_SECRET"], algorithms=[ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise AuthRedirect(True)
    except jwt.InvalidTokenError:
        raise AuthRedirect(False)
    return {"id": int(p["sub"]), "nome": p["nome"], "email": p["email"],
            "perfil": p.get("perfil", "atendente"), "exp": p["exp"]}


def somente_admin(user: dict = Depends(usuario_atual)) -> dict:
    """Só o perfil admin passa. O perfil é conferido NO BANCO (não apenas no token):
    se um admin for rebaixado, o bloqueio vale já na próxima requisição."""
    row = fetch_one("SELECT perfil FROM usuarios WHERE id = %s", (user["id"],))
    if not row or row["perfil"] != "admin":
        raise HTTPException(403, "Acesso restrito ao administrador.")
    return user
