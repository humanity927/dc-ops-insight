from app.db.models import HostDetail
from app.db.session import SessionLocal
from app.main import app
from fastapi.testclient import TestClient


def test_health_api() -> None:
    with SessionLocal() as db:
        db.add(
            HostDetail(
                hostid="host001",
                hostname="server-001.hismartlab.cn",
                owner="张三",
                model="Dell R750",
                location1="A机房",
                location2="机柜01",
            )
        )
        db.commit()

    client = TestClient(app)
    response = client.get("/api/health")

    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["hosts"] == 1
