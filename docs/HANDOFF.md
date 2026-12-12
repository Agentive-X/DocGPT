# DocGPT handoff and plan

Last updated: 2026-12-12

## Source of truth

Public page: https://www.agentivex.online/agents/docgpt. DocGPT is the Medical Agent: drafts clinical notes, chart summaries, patient replies, referral letters, and prior authorizations in the practice's templates, with every draft reviewed by a clinician. Guardrails: clinician review before chart or patient use; urgent symptoms escalated; no diagnosis or prescribing.

## Plan

| # | Step | Status |
|---|---|---|
| 1 | Fixed fictional note example. | Done (earlier PR) |
| 2 | **Safety-first note intake** (`POST /api/v1/note-intake`): reject text with patient identifiers (HTTP 422, nothing processed); screen for urgent red-flag symptoms and escalate; sort clinician-labeled dictation (S/O/A/P, Meds, Allergies) into sections verbatim. No generated clinical content. | Done (PR feat/docgpt-note-intake) |
| 3 | Clinician-reviewed evaluation set for identifier and red-flag detection (recall targets approved by a clinical owner). | Next |
| 4 | Template-driven drafting with a model (note, referral letter, patient reply) from labeled dictation, every sentence traceable to the source text; behind an explicit opt-in. | Blocked on owner (BAA-eligible model provider, clinical reviewer) |
| 5 | EHR read/write integration (FHIR) with per-action clinician approval. | Blocked on owner (HIPAA role, EHR vendor, security review) |

## Verification (2026-12-12)

- `python -m pytest services/api/tests`: 9 passed (4 existing + 5 new).
- `npm run build` in `apps/web` (includes typecheck): passed.
- Not verified: browser UI; detection recall on realistic text.

## Known gaps and risks

- Identifier and red-flag checks are English keyword patterns; they will miss cases and can over-trigger. They are a safety net, not de-identification or triage.
- No real patient data may be used until HIPAA roles, a BAA, and security controls are approved (platform PD-008).

## Open decisions for the owner

1. Clinical owner to approve red-flag list and escalation wording.
2. Covered-entity / business-associate role for the first customers; BAA-eligible model provider.
