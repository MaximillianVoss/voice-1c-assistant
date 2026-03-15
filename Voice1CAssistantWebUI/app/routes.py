from __future__ import annotations

import os

from fastapi import APIRouter, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

router = APIRouter()
templates = Jinja2Templates(directory="app/templates")


@router.get("/", response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "backend_url": os.getenv("BACKEND_URL", "http://localhost:8000").rstrip("/"),
        },
    )


@router.get("/health")
def health():
    return {"status": "ok"}
