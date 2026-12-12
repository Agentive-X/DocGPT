"""Safety-first intake for synthetic clinical dictation.

1. Reject text that looks like it contains patient identifiers.
2. Screen for urgent red-flag symptoms and escalate before anything else.
3. Sort clinician-labeled dictation into SOAP sections verbatim.

No diagnosis, triage decision, treatment suggestion, or generated clinical
content is produced. Every output is a draft for clinician review.
"""

import re
from dataclasses import dataclass
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


@dataclass(frozen=True)
class Pattern:
    rule_id: str
    description: str
    regex: re.Pattern[str]


IDENTIFIER_PATTERNS: tuple[Pattern, ...] = (
    Pattern("email", "Email address", re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b")),
    Pattern("phone", "Phone number", re.compile(r"(?<!\d)(?:\+?\d{1,3}[\s.-]?)?\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}(?!\d)")),
    Pattern("ssn", "Social Security number", re.compile(r"\b\d{3}-\d{2}-\d{4}\b")),
    Pattern("record-number", "Medical record or account number", re.compile(r"\b(?:MRN|medical record (?:number|no\.?)|account (?:number|no\.?)|NHS (?:number|no\.?))\s*[:#]?\s*\w+", re.IGNORECASE)),
    Pattern("date-of-birth", "Date of birth", re.compile(r"\b(?:DOB|date of birth|born on)\b", re.IGNORECASE)),
    Pattern("full-date", "Full calendar date", re.compile(r"\b(?:\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}-\d{2}-\d{2})\b")),
    Pattern("street-address", "Street address", re.compile(r"\b\d{1,5}\s+(?:[A-Z][a-z]+\s){1,3}(?:Street|St|Avenue|Ave|Road|Rd|Lane|Ln|Drive|Dr|Boulevard|Blvd)\b")),
    Pattern("named-patient", "Patient name", re.compile(r"\b(?:patient(?: name)?|pt|name)\s*[:=]\s*[A-Z][a-z]+", re.IGNORECASE)),
)

RED_FLAGS: tuple[Pattern, ...] = (
    Pattern("chest-pain", "Chest pain or pressure", re.compile(r"\bchest (?:pain|pressure|tightness)\b", re.IGNORECASE)),
    Pattern("breathing", "Severe breathing difficulty", re.compile(r"\b(?:shortness of breath|difficulty breathing|can(?:no|')t breathe|struggling to breathe)\b", re.IGNORECASE)),
    Pattern("stroke", "Possible stroke signs", re.compile(r"\b(?:facial droop|slurred speech|sudden (?:weakness|numbness)|one-sided weakness)\b", re.IGNORECASE)),
    Pattern("self-harm", "Suicidal thoughts or self-harm", re.compile(r"\b(?:suicid\w*|self[- ]harm|kill (?:myself|himself|herself|themselves)|overdose)\b", re.IGNORECASE)),
    Pattern("bleeding", "Severe bleeding", re.compile(r"\b(?:severe|heavy|uncontrolled) bleeding\b|\bvomiting blood\b|\bcoughing (?:up )?blood\b", re.IGNORECASE)),
    Pattern("anaphylaxis", "Possible anaphylaxis", re.compile(r"\b(?:anaphyla\w+|throat (?:swelling|closing)|swollen (?:tongue|throat))\b", re.IGNORECASE)),
    Pattern("consciousness", "Loss of consciousness or seizure", re.compile(r"\b(?:unconscious|unresponsive|passed out|fainted|seizure)\b", re.IGNORECASE)),
)

SECTION_LABELS: dict[str, str] = {
    "s": "Subjective", "subjective": "Subjective", "hpi": "Subjective", "history": "Subjective",
    "o": "Objective", "objective": "Objective", "exam": "Objective", "vitals": "Objective",
    "a": "Assessment", "assessment": "Assessment", "impression": "Assessment",
    "p": "Plan", "plan": "Plan",
    "meds": "Medications", "medications": "Medications",
    "allergies": "Allergies",
}
SECTION_ORDER = ["Subjective", "Objective", "Assessment", "Plan", "Medications", "Allergies", "Unlabeled"]
LABEL_PATTERN = re.compile(r"^\s*(" + "|".join(sorted(map(re.escape, SECTION_LABELS), key=len, reverse=True)) + r")\s*:\s*", re.IGNORECASE)

INTAKE_LIMITATIONS = [
    "Draft for clinician review only. Not for chart entry or patient communication without review.",
    "Sections contain the dictated text verbatim; DocGPT added no clinical content, diagnosis, or advice.",
    "Identifier and red-flag checks are keyword patterns and will miss some cases.",
    "Use synthetic or de-identified text only.",
]


class NoteIntakeRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    dictation: str = Field(min_length=10, max_length=20_000)


class Finding(BaseModel):
    rule_id: str
    description: str
    line: int


class NoteSection(BaseModel):
    heading: str
    lines: list[str]


class NoteIntakeResult(BaseModel):
    status: Literal["urgent_escalation", "draft_requires_clinician_review"]
    escalation: list[Finding]
    escalation_message: str | None
    sections: list[NoteSection]
    limitations: list[str]


def _scan(text: str, patterns: tuple[Pattern, ...]) -> list[Finding]:
    findings: list[Finding] = []
    for number, line in enumerate(text.splitlines(), start=1):
        for pattern in patterns:
            if pattern.regex.search(line):
                findings.append(Finding(rule_id=pattern.rule_id, description=pattern.description, line=number))
    return findings


def find_identifiers(text: str) -> list[Finding]:
    return _scan(text, IDENTIFIER_PATTERNS)


def sort_sections(text: str) -> list[NoteSection]:
    buckets: dict[str, list[str]] = {}
    current = "Unlabeled"
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        match = LABEL_PATTERN.match(line)
        if match:
            current = SECTION_LABELS[match.group(1).casefold()]
            line = line[match.end():].strip()
            if not line:
                continue
        buckets.setdefault(current, []).append(line)
    return [NoteSection(heading=h, lines=buckets[h]) for h in SECTION_ORDER if h in buckets]


def process_intake(request: NoteIntakeRequest) -> NoteIntakeResult:
    red_flags = _scan(request.dictation, RED_FLAGS)
    status: Literal["urgent_escalation", "draft_requires_clinician_review"] = (
        "urgent_escalation" if red_flags else "draft_requires_clinician_review"
    )
    message = (
        "Possible urgent symptoms were mentioned. A clinician must review this now; "
        "follow your organization's emergency escalation protocol."
        if red_flags
        else None
    )
    return NoteIntakeResult(
        status=status,
        escalation=red_flags,
        escalation_message=message,
        sections=sort_sections(request.dictation),
        limitations=INTAKE_LIMITATIONS,
    )
