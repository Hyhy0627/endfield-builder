from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.repositories.health import ping_database


def database_ready(session: Session) -> bool:
    try:
        return ping_database(session)
    except SQLAlchemyError:
        return False
