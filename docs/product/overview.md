# DocGPT product overview

## Status and source

This working product brief is based on the public product page reviewed on 2026-11-30. It describes intended behavior, not proof of implementation or production readiness. See https://www.agentivex.online/agents/docgpt.

## MVP implementation status

The local prototype accepts synthetic or de-identified dictation (`POST /api/v1/note-intake`). It rejects text that appears to contain patient identifiers, escalates urgent red-flag symptoms, and sorts clinician-labeled lines into SOAP sections verbatim. It generates no clinical content, diagnosis, triage decision, or treatment suggestion; outputs are drafts requiring clinician review. There is no model, EHR connection, authentication, or persistence. No statement about HIPAA applicability or compliance is made. See [HANDOFF](../HANDOFF.md).

## Users and outcome

Clinical documentation assistant that drafts visit notes, chart summaries, patient-message replies, referrals, prior authorizations, clinical references, and coding suggestions.

## Target primary workflows

- Ingest an authorized transcript, chart context, or patient message.
- Draft a template-aligned clinical document with source context.
- Route urgent symptoms and every clinical draft to clinician review before use.

## Prototype workflow

1. Paste synthetic dictation with optional section labels.
2. If identifiers are found, remove them and retry; if red flags are found, the result leads with an escalation notice.
3. Review the verbatim draft sections; nothing is saved or sent.

## Guardrails and non-goals

- Never diagnose or prescribe.
- Nothing is written to a chart or sent to a patient without clinician approval.
- Urgent symptoms are escalated; clinical references include citations and uncertainty.

## Acceptance conditions

- The user can review inputs, evidence, output, and uncertainty before relying on consequential results.
- Every action is authorized for the current workspace and actor; cross-tenant access is denied and tested.
- External effects are disabled by default until the product owner approves a scoped policy and human-review path.
- Failures, incomplete data, and escalation are visible; retries do not duplicate irreversible work.
- Domain evaluation uses reviewed synthetic cases and named acceptance thresholds.

## Open product decisions

- Confirm covered-entity/business-associate roles and contractual requirements for each customer.
- Approve clinical evaluation cases, urgent-symptom escalation, and permitted EHR workflow before implementation.
