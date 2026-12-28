from fastapi.testclient import TestClient
import os

from app.main import app


def test_health():
    with TestClient(app) as client:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "healthy"}


def test_similarity_api():
    with TestClient(app) as client:
        response = client.post("/similar-tickets", json={
            "subject": "Recent transactions missing after nightly sync",
            "description": "The latest transactions are missing because source exports use local time while the sync window uses UTC.",
            "k": 3,
        })
        assert response.status_code == 200
        body = response.json()
        assert "T-1104" in [match["ticket_id"] for match in body["matches"]]


def test_request_id_is_returned():
    with TestClient(app) as client:
        response = client.post("/similar-tickets", json={
            "subject": "Salesforce opportunity data no longer updates",
            "description": "The revenue dashboard has not refreshed Salesforce opportunities for three days.",
            "k": 3,
        }, headers={"X-Request-ID": "test-request-123"})
        assert response.headers["X-Request-ID"] == "test-request-123"


def test_subject_length_guardrail():
    with TestClient(app) as client:
        response = client.post("/similar-tickets", json={
            "subject": "x" * 201,
            "description": "Valid description",
            "k": 3,
        })
        assert response.status_code == 422


def test_payload_size_guardrail():
    with TestClient(app) as client:
        response = client.post(
            "/similar-tickets",
            content=b"x" * (64 * 1024 + 1),
            headers={"Content-Type": "application/json"},
        )
        assert response.status_code == 413


def test_ready_endpoint():
    with TestClient(app) as client:
        response = client.get("/ready")
        assert response.status_code == 200
        assert response.json()["status"] == "ready"


def test_ingestion_requires_permission_when_auth_enabled(monkeypatch):
    monkeypatch.setenv("AUTH_ENABLED", "true")
    monkeypatch.setenv("OIDC_ISSUER", "https://issuer.example")
    monkeypatch.setenv("OIDC_AUDIENCE", "api")
    monkeypatch.setenv("OIDC_JWKS_URL", "https://issuer.example/.well-known/jwks.json")
    with TestClient(app) as client:
        response = client.post("/ingestion/batches", json={
            "source": "jira",
            "tickets": [{
                "source_ticket_id": "SUP-1",
                "category": "render",
                "subject": "Chart empty",
                "description": "Revenue chart is empty.",
                "resolution_notes": "Fix filter.",
                "tags": [],
                "status": "resolved",
            }],
        })
        assert response.status_code == 401
