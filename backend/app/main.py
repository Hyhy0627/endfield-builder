from fastapi import FastAPI

from app.api.v1.health import router as health_router
from app.core.database import database_lifespan
from app.core.errors import register_error_handlers
from app.schemas.error import ErrorResponse

app = FastAPI(
    title="Arknights: Endfield AI Team Builder",
    lifespan=database_lifespan,
    responses={status: {"model": ErrorResponse} for status in (404, 422, 500)},
)
register_error_handlers(app)
app.include_router(health_router, prefix="/api/v1")
