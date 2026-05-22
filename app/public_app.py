from __future__ import annotations

from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from .config import load_settings
from .database import create_registration, init_db

settings = load_settings()
app = FastAPI(title="Public registration form", docs_url=None, redoc_url=None)
templates = Jinja2Templates(directory="app/templates")
app.mount("/static", StaticFiles(directory="app/static"), name="static")


@app.on_event("startup")
def startup() -> None:
    init_db(settings.database_path)


@app.get("/", response_class=HTMLResponse)
def index(request: Request) -> HTMLResponse:
    return templates.TemplateResponse("public/index.html", {"request": request})


@app.post("/register")
def register(
    display_name: str = Form(..., min_length=2, max_length=80),
    email: str = Form("", max_length=120),
    steam_profile_url: str = Form("", max_length=250),
    comment: str = Form("", max_length=500),
) -> RedirectResponse:
    create_registration(
        settings.database_path,
        display_name=display_name.strip(),
        email=email.strip() or None,
        steam_profile_url=steam_profile_url.strip() or None,
        comment=comment.strip() or None,
    )
    return RedirectResponse(url="/thanks", status_code=303)


@app.get("/thanks", response_class=HTMLResponse)
def thanks(request: Request) -> HTMLResponse:
    return templates.TemplateResponse("public/thanks.html", {"request": request})
