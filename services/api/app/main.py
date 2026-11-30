from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel


class DemoSection(BaseModel):
    heading: str
    text: str


class DemoNote(BaseModel):
    demo_id: str
    label: str
    sections: list[DemoSection]
    notice: str


DEMO_NOTE = DemoNote(
    demo_id="docgpt-synthetic-001",
    label="Fictional administrative follow-up",
    sections=[
        DemoSection(
            heading="Encounter context",
            text="Fictional outpatient follow-up example; no patient details are included.",
        ),
        DemoSection(
            heading="Clinician-provided notes",
            text="The clinician discussed appointment scheduling and follow-up logistics.",
        ),
        DemoSection(
            heading="Assessment",
            text="Not included. This prototype does not generate diagnoses.",
        ),
        DemoSection(
            heading="Plan",
            text="Not included. This prototype does not generate treatment recommendations.",
        ),
    ],
    notice=(
        "Fixed fictional sample only. This is not a medical record, clinical "
        "recommendation, or substitute for clinician review."
    ),
)

app = FastAPI(
    title="DocGPT Synthetic Demo API",
    version="0.1.0",
    description="Local-only API returning one fixed fictional documentation sample.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5173",
        "http://localhost:5173",
    ],
    allow_methods=["GET"],
    allow_headers=["Content-Type"],
)


@app.get("/healthz")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/api/v1/demo-note", response_model=DemoNote)
def get_demo_note() -> DemoNote:
    return DEMO_NOTE
