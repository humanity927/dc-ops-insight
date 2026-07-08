import os

os.environ["AUTO_INGEST"] = "false"
os.environ["DATABASE_URL"] = "sqlite:///:memory:"

import pytest
from app.db.models import Base
from app.db.session import SessionLocal, engine


@pytest.fixture(autouse=True)
def reset_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def db_session():
    with SessionLocal() as session:
        yield session
