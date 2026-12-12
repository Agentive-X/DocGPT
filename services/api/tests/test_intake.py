from fastapi.testclient import TestClient

from services.api.app.main import app

client = TestClient(app)

DICTATION = """Follow-up visit for synthetic adult patient.
S: Reports improved sleep, mild knee ache after walking.
O: BP 128/82, knee without swelling.
A: Knee ache, improving.
P: Continue home exercises; review in 6 weeks.
Allergies: none known
"""


def post(text: str):
    return client.post("/api/v1/note-intake", json={"dictation": text})


def test_sections_are_sorted_verbatim_and_require_review() -> None:
    body = post(DICTATION).json()
    assert body["status"] == "draft_requires_clinician_review"
    sections = {s["heading"]: s["lines"] for s in body["sections"]}
    assert list(sections) == ["Subjective", "Objective", "Assessment", "Plan", "Allergies", "Unlabeled"]
    assert sections["Objective"] == ["BP 128/82, knee without swelling."]
    assert sections["Unlabeled"] == ["Follow-up visit for synthetic adult patient."]
    assert any("clinician review" in item for item in body["limitations"])


def test_red_flags_escalate() -> None:
    body = post(DICTATION + "Patient also mentions chest pain on exertion and slurred speech.\n").json()
    assert body["status"] == "urgent_escalation"
    assert {f["rule_id"] for f in body["escalation"]} == {"chest-pain", "stroke"}
    assert body["escalation_message"]


def test_identifiers_are_rejected_before_processing() -> None:
    for text in [
        DICTATION + "MRN: 445566\n",
        DICTATION + "Call back at 555-201-3344\n",
        DICTATION + "DOB 1980\n",
        DICTATION + "Patient: Jordan presented today\n",
    ]:
        response = post(text)
        assert response.status_code == 422
        assert response.json()["detail"]["identifiers"]


def test_label_requires_colon_so_clinical_terms_are_not_labels() -> None:
    sections = post("History of a-fib noted by clinician.\nPlan: monitor.\n").json()["sections"]
    assert sections[0]["heading"] == "Plan"
    assert sections[1] == {"heading": "Unlabeled", "lines": ["History of a-fib noted by clinician."]}


def test_bounds_and_unknown_fields() -> None:
    assert post("short").status_code == 422
    assert client.post("/api/v1/note-intake", json={"dictation": DICTATION, "patient_id": "1"}).status_code == 422
