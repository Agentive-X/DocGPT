from fastapi.testclient import TestClient

from services.api.app.main import DEMO_NOTE, app

client = TestClient(app)


def test_health_check() -> None:
    response = client.get("/healthz")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_demo_note_returns_the_fixed_synthetic_sample() -> None:
    response = client.get("/api/v1/demo-note")

    assert response.status_code == 200
    assert response.json() == DEMO_NOTE.model_dump()
    assert response.json()["demo_id"] == "docgpt-synthetic-001"
    assert response.json()["sections"][2]["text"] == (
        "Not included. This prototype does not generate diagnoses."
    )
    assert response.json()["sections"][3]["text"] == (
        "Not included. This prototype does not generate treatment recommendations."
    )


def test_demo_api_does_not_accept_posted_patient_content() -> None:
    response = client.post(
        "/api/v1/demo-note",
        json={"patient_name": "Example", "clinical_notes": "Example text"},
    )

    assert response.status_code == 405


def test_demo_api_allows_only_local_development_origins() -> None:
    allowed = client.options(
        "/api/v1/demo-note",
        headers={
            "Origin": "http://127.0.0.1:5173",
            "Access-Control-Request-Method": "GET",
        },
    )
    rejected = client.options(
        "/api/v1/demo-note",
        headers={
            "Origin": "https://untrusted.example",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert allowed.status_code == 200
    assert allowed.headers["access-control-allow-origin"] == "http://127.0.0.1:5173"
    assert rejected.status_code == 400
