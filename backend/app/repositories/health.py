from sqlalchemy import select
from sqlalchemy.orm import Session


def ping_database(session: Session) -> bool:
    return session.scalar(select(1)) == 1
