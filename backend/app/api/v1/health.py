from fastapi import APIRouter, Depends, Response
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.core.database import get_session
from app.schemas.health import DatabaseUnavailable, HealthStatus
from app.services.health import database_ready

router = APIRouter()


@router.get(
    "/health",
    response_model=HealthStatus,
    responses={503: {"model": DatabaseUnavailable}},
)
def health(response: Response, session: Session = Depends(get_session)):
    """Kiểm tra khả năng phục vụ của backend và kết nối PostgreSQL."""
    headers = {"Cache-Control": "no-store"}
    if not database_ready(session):
        return JSONResponse(
            status_code=503, content=DatabaseUnavailable().model_dump(), headers=headers
        )
    response.headers.update(headers)
    return HealthStatus()
