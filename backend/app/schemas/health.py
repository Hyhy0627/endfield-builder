from typing import Literal

from pydantic import BaseModel


class HealthStatus(BaseModel):
    backend: Literal["ok"] = "ok"
    database: Literal["ok"] = "ok"


class UnavailableDetails(BaseModel):
    backend: Literal["ok"] = "ok"
    database: Literal["unavailable"] = "unavailable"


class DatabaseUnavailable(BaseModel):
    code: Literal["DATABASE_UNAVAILABLE"] = "DATABASE_UNAVAILABLE"
    message: str = "Không thể kết nối PostgreSQL."
    details: UnavailableDetails = UnavailableDetails()
