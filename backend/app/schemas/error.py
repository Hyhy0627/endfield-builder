from pydantic import BaseModel, JsonValue


class ErrorResponse(BaseModel):
    """Common public envelope; never put raw exceptions or request values here."""

    code: str
    message: str
    details: dict[str, JsonValue] | list[dict[str, JsonValue]] | None = None
