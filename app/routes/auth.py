import os

from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from app.database import fetch_one
from app.security import (_DUMMY_HASH, COOKIE_NAME, criar_token, session_minutes,
                          verificar_senha)
from app.templating import templates

router = APIRouter()


@router.get("/")
def raiz():
    return RedirectResponse("/dashboard", status_code=303)


@router.get("/login", response_class=HTMLResponse)
def login_page(request: Request):
    expired = request.query_params.get("expired") == "1"
    return templates.TemplateResponse(request, "login.html", {"expired": expired, "erro": None})


@router.post("/login", response_class=HTMLResponse)
def login(request: Request, email: str = Form(...), senha: str = Form(...)):
    u = fetch_one("SELECT id, nome, email, senha_hash, perfil FROM usuarios WHERE email = %s",
                  (email.strip().lower(),))
    # compara sempre um hash (mesmo sem usuário) e devolve mensagem única: não revela qual campo errou
    ok = verificar_senha(senha, u["senha_hash"] if u else _DUMMY_HASH)
    if not u or not ok:
        return templates.TemplateResponse(
            request, "login.html",
            {"expired": False, "erro": "E-mail ou senha inválidos."}, status_code=401)
    resp = RedirectResponse("/dashboard", status_code=303)
    resp.set_cookie(COOKIE_NAME, criar_token(u), httponly=True, samesite="lax", path="/",
                    secure=bool(os.getenv("VERCEL")),
                    max_age=session_minutes() * 60 + 3600)  # o JWT (exp) decide a expiração
    return resp


@router.post("/logout")
def logout():
    resp = RedirectResponse("/login", status_code=303)
    resp.delete_cookie(COOKIE_NAME, path="/")
    return resp
