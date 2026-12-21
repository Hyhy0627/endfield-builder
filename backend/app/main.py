from fastapi import FastAPI

from app.api.v1.health import router as health_router
from app.core.database import database_lifespan

app = FastAPI(
    title="Arknights: Endfield AI Team Builder",
    lifespan=database_lifespan,
)
app.include_router(health_router, prefix="/api/v1")
