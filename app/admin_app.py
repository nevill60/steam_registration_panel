from __future__ import annotations

from fastapi import Depends, FastAPI, Form, HTTPException, Request, Response
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from .config import AdminUser, load_settings
from .database import count_new_registrations, init_db, list_registrations, mark_all_seen
from .security import create_session_token, read_session_token, verify_password

settings = load_settings()
app = FastAPI(title="Admin panel", docs_url=None, redoc_url=None)
templates = Jinja2Templates(directory="app/templates")
app.mount("/static", StaticFiles(directory="app/static"), name="static")
SESSION_COOKIE = "admin_session"


@app.on_event("startup")
def startup() -> None:
    init_db(settings.database_path)


def _find_admin(username: str) -> AdminUser | None:
    for admin in settings.admins:
        if admin.username == username:
            return admin
    return None


def current_admin(request: Request) -> str:
    token = request.cookies.get(SESSION_COOKIE)
    session = read_session_token(token, settings.secret_key)
    if not session or not _find_admin(session.username):
        raise HTTPException(status_code=401, detail="Not authenticated")
    return session.username


def redirect_to_login() -> RedirectResponse:
    return RedirectResponse(url="/login", status_code=303)


@app.get("/", response_class=HTMLResponse)
def root(request: Request) -> Response:
    try:
        current_admin(request)
    except HTTPException:
        return redirect_to_login()
    return RedirectResponse(url="/dashboard", status_code=303)


@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request) -> HTMLResponse:
    return templates.TemplateResponse("admin/login.html", {"request": request, "error": None})


@app.post("/login", response_class=HTMLResponse)
def login(request: Request, username: str = Form(...), password: str = Form(...)) -> Response:
    admin = _find_admin(username.strip())
    if not admin or not verify_password(password, admin.password_hash):
        return templates.TemplateResponse(
            "admin/login.html",
            {"request": request, "error": "Неверный логин или пароль"},
            status_code=401,
        )

    token = create_session_token(admin.username, settings.secret_key, settings.session_ttl_seconds)
    response = RedirectResponse(url="/dashboard", status_code=303)
    response.set_cookie(
        SESSION_COOKIE,
        token,
        httponly=True,
        secure=settings.cookie_secure,
        samesite="lax",
        max_age=settings.session_ttl_seconds,
    )
    return response


@app.post("/logout")
def logout() -> RedirectResponse:
    response = RedirectResponse(url="/login", status_code=303)
    response.delete_cookie(SESSION_COOKIE)
    return response


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request, admin: str = Depends(current_admin)) -> HTMLResponse:
    rows = list_registrations(settings.database_path, limit=200)
    new_count = count_new_registrations(settings.database_path)
    return templates.TemplateResponse(
        "admin/dashboard.html",
        {"request": request, "admin": admin, "rows": rows, "new_count": new_count},
    )


@app.post("/mark-seen")
def mark_seen(admin: str = Depends(current_admin)) -> RedirectResponse:
    mark_all_seen(settings.database_path)
    return RedirectResponse(url="/dashboard", status_code=303)


@app.get("/api/registrations")
def api_registrations(admin: str = Depends(current_admin)) -> dict:
    return {"items": list_registrations(settings.database_path, limit=200)}
