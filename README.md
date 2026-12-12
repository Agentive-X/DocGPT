# DocGPT

![DocGPT logo](https://www.agentivex.online/agent-logos/docgpt.png)

**Medical Agent by [AgentiveX](https://www.agentivex.online/)**

DocGPT's product direction is clinician-reviewed clinical documentation. This repository currently contains only a local synthetic prototype that previews one fixed, fictional administrative note.

See [docs/HANDOFF.md](docs/HANDOFF.md) for the current plan and status, including safety-first note intake (`POST /api/v1/note-intake`).

## Prototype boundary

- The API returns one fixed synthetic example. The UI has no free-text, file-upload, patient-record, or EHR input.
- No real patient information is accepted, stored, or transmitted. Do not use the prototype for patient care or enter PHI.
- No AI/model, diagnosis, triage, treatment recommendation, chart write, patient message, authentication, or persistence is implemented.
- The output is a static sample, not a medical record or clinical guidance. Healthcare governance remains necessary before any clinical use.

[Meet DocGPT](https://www.agentivex.online/agents/docgpt)

## Local development

Requirements: Node.js 22+ and Python 3.11+.

Create a Python virtual environment and install the pinned API/test dependencies:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r services\api\requirements.txt
```

Start the API in one terminal:

```powershell
.\.venv\Scripts\python.exe -m uvicorn services.api.app.main:app --reload --host 127.0.0.1 --port 8000
```

Install and start the web app in another terminal:

```powershell
npm ci --prefix apps\web
npm run dev --prefix apps\web
```

Open the local Vite URL printed in the terminal. The API listens only on loopback.

## Checks

```powershell
.\.venv\Scripts\python.exe -m pytest services\api\tests
npm ci --prefix apps\web
npm run build --prefix apps\web
```

## Engineering documentation

- [Product overview](docs/product/overview.md)
- [Architecture](docs/architecture/overview.md)
- [Security baseline](docs/security/baseline.md)
- [Operations readiness](docs/operations/readiness.md)
- [Contributing](CONTRIBUTING.md)
- [Security reporting](SECURITY.md)
