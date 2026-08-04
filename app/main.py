from fastapi import FastAPI

from app.api.v1 import api_router
from app.api.v1.health import router as health_router
from app.api.v1.statistics import router as statistics_router
from app.infrastructure.logging import setup_logging

setup_logging()

app = FastAPI(
    title="GitHub Analytics API",
    description="API para recopilar, procesar y exponer métricas sobre repositorios de GitHub.",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.include_router(api_router)
app.include_router(health_router, prefix="/api/v1/repositories", tags=["health"])
app.include_router(statistics_router, prefix="/api/v1/repositories", tags=["statistics"])


@app.get("/health")
async def health_check() -> dict:
    return {"status": "ok"}
