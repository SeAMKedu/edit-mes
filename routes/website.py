from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from config import config


router = APIRouter(prefix="/web", tags=["Website"])
templates = Jinja2Templates(directory="templates")


@router.get("/home", response_class=HTMLResponse)
def render_home_webpage(request: Request):
    context = {"request": request, "path": "home"}
    return templates.TemplateResponse("home.html", context)


@router.get("/mfg", response_class=HTMLResponse)
def render_manufacturing_orders_webpage(request: Request):
    context = {"request": request, "path": "mfg"}
    return templates.TemplateResponse("mfg.html", context)


@router.get("/cpf", response_class=HTMLResponse)
def render_cell_phone_factory_webpage(request: Request):
    context = {"request": request, "path": "cpf"}
    return templates.TemplateResponse("cpf.html", context)


@router.get("/fms", response_class=HTMLResponse)
def render_fms_cell_webpage(request: Request):
    context = {"request": request, "path": "fms", "config": config.fms}
    return templates.TemplateResponse("fms.html", context)
