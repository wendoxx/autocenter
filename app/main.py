from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from app.routes import agendamentos, auth, clientes, dashboard, usuarios, veiculos
from app.security import COOKIE_NAME, AuthRedirect

app = FastAPI(title="AutoCenter Express", docs_url=None, redoc_url=None)
app.mount("/static", StaticFiles(directory=str(Path(__file__).parent / "static")), name="static")


@app.exception_handler(AuthRedirect)
async def auth_redirect(request: Request, exc: AuthRedirect):
    """Sem sessão válida: páginas vão ao login; chamadas /api/ recebem 401 (o JS redireciona)."""
    if request.url.path.startswith("/api/"):
        msg = "Sessão expirada." if exc.expired else "Não autenticado."
        resp = JSONResponse({"detail": msg}, status_code=401)
    else:
        resp = RedirectResponse("/login?expired=1" if exc.expired else "/login", status_code=303)
    resp.delete_cookie(COOKIE_NAME, path="/")
    return resp


for r in (auth, dashboard, clientes, veiculos, agendamentos, usuarios):
    app.include_router(r.router)
