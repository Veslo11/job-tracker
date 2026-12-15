import os

os.environ.setdefault(
    "DATABASE_URL",
    "postgresql+psycopg://jobtracker:jobtracker@localhost:5432/jobtracker_test",
)

import pytest
from fastapi.testclient import TestClient
from sqlmodel import SQLModel

from main import app, engine


@pytest.fixture(autouse=True)
def clean_db():
    # Start every test with empty tables so tests don't depend on each other
    SQLModel.metadata.drop_all(engine)
    SQLModel.metadata.create_all(engine)
    yield


def test_health():
    with TestClient(app) as client:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}

def test_create_job():
    with TestClient(app) as client:
        response = client.post("/jobs", json={"company" : "Test company", "position" : "DevOps"})
        assert response.status_code == 201
        data = response.json()
        assert data["status"] == "applied"
        assert data["company"] == "Test company"
        assert data["position"] == "DevOps"
        assert data["id"]

def test_invalid_status():
    with TestClient(app) as client:
        response = client.post("/jobs", json={"company": "Test", "position": "Test", "status": "banana"})
        assert response.status_code == 422

def test_job_not_found():
    with TestClient(app) as client:
        response = client.get("/jobs/9999")
        assert response.status_code == 404