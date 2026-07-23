from datetime import date

from fastapi.testclient import TestClient

from app.db.seed import seed_reference_data
from app.db.session import Base, SessionLocal, engine
from app.main import app


def setup_module():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed_reference_data(db)


def test_varieties_endpoint_returns_seeded_varieties():
    client = TestClient(app)
    response = client.get("/api/v1/varieties")
    assert response.status_code == 200
    names = {item["name"] for item in response.json()}
    assert "Shangi" in names


def test_create_report_with_coordinates():
    client = TestClient(app)
    response = client.post(
        "/api/v1/reports",
        json={
            "variety": "Shangi",
            "location": {"lat": -0.303, "lon": 36.08},
            "planting_date": date.today().isoformat(),
            "seed_source": "certified",
        },
    )
    assert response.status_code == 201
    body = response.json()
    report_json = client.get(f"{body['report_url']}.json")
    assert report_json.status_code == 200
    assert report_json.json()["inputs"]["variety"] == "Shangi"
