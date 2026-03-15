from __future__ import annotations

import os

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.routes import router

app = FastAPI(title=os.getenv("APP_NAME", "Voice1CAssistantWebUI"))

app.include_router(router)
app.mount("/static", StaticFiles(directory="app/static"), name="static")
