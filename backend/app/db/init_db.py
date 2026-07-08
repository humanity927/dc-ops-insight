from sqlalchemy.orm import Session

from app.db.models import Base, HostDetail
from app.db.session import engine


def init_db() -> None:
    Base.metadata.create_all(bind=engine)


def has_data(db: Session) -> bool:
    return db.query(HostDetail).limit(1).first() is not None
