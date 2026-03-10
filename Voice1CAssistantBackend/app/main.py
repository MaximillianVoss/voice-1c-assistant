from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.api.routes_health import router as health_router
from app.web.routes import router as web_router

app = FastAPI(title="Voice1CAssistantBackend")

app.include_router(health_router)
app.include_router(web_router)

app.mount("/static", StaticFiles(directory="app/web/static"), name="static")