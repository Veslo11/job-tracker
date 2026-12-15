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

def add_jobs(client):
    client.post("/jobs", json={"company": "Microsoft", "position": "Software Engineer"})
    client.post("/jobs", json={"company": "Acme Soft", "position": "DevOps", "status": "interview"})
    client.post("/jobs", json={"company": "Google", "position": "Data Analyst", "status": "interview"})
    client.post("/jobs", json={"company": "100% Remote", "position": "QA"})


def test_search_position_partial_case_insensitive():
    with TestClient(app) as client:
        add_jobs(client)
        response = client.get("/jobs", params={"q": "SOFT", "search_by": "position"})
        assert response.status_code == 200
        assert [j["position"] for j in response.json()] == ["Software Engineer"]


def test_search_company():
    with TestClient(app) as client:
        add_jobs(client)
        response = client.get("/jobs", params={"q": "soft", "search_by": "company"})
        assert sorted(j["company"] for j in response.json()) == ["Acme Soft", "Microsoft"]


def test_search_defaults_to_company():
    with TestClient(app) as client:
        add_jobs(client)
        response = client.get("/jobs", params={"q": "goo"})
        assert [j["company"] for j in response.json()] == ["Google"]


def test_search_combined_with_status():
    with TestClient(app) as client:
        add_jobs(client)
        response = client.get("/jobs", params={"q": "soft", "search_by": "company", "status": "interview"})
        assert [j["company"] for j in response.json()] == ["Acme Soft"]


def test_search_no_results():
    with TestClient(app) as client:
        add_jobs(client)
        response = client.get("/jobs", params={"q": "nothing-matches"})
        assert response.status_code == 200
        assert response.json() == []


def test_search_wildcards_are_literal():
    with TestClient(app) as client:
        add_jobs(client)
        response = client.get("/jobs", params={"q": "%"})
        assert [j["company"] for j in response.json()] == ["100% Remote"]


def test_blank_search_returns_all():
    with TestClient(app) as client:
        add_jobs(client)
        response = client.get("/jobs", params={"q": "   "})
        assert len(response.json()) == 4


def test_invalid_search_by():
    with TestClient(app) as client:
        response = client.get("/jobs", params={"q": "x", "search_by": "notes"})
        assert response.status_code == 422
