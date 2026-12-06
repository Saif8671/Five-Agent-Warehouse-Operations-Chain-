# Five-Agent Warehouse Operations Chain

A multi-agent commerce and warehouse operations system that coordinates receiving, preparation, packing, returns, and recovery into one auditable end-to-end workflow.

Built around a shared evidence contract, this project demonstrates how independent agents can participate in a connected workflow while the orchestrator remains responsible for routing, workflow state, validation, retries, overrides, and final outcomes.

## Key Features

- **Five connected agents** for Receiving, Prep, Pack, Returns, and Recovery
- **Evidence-based decisions** with PASS, FAIL, and UNCERTAIN verdicts
- **Immutable evidence records** protected against conflicting rewrites
- **Centralized workflow orchestration** with route-aware stage selection
- **In-process and HTTP agent execution** modes
- **Transparent audit trail** for transitions, retries, failures, and human overrides
- **REST APIs** for workflows, evidence, health checks, and resume operations
- **Interactive test UI** for running individual stages or complete pipelines
- **Next.js demonstration frontend** with pipeline tracing and case exploration
- **Comprehensive integration and end-to-end test coverage**

## How the Pipeline Works

```text
Receiving → Prep / Pack → Returns → Recovery → Final Outcome
```

Each stage receives a structured agent input containing the subject, applicable captures, and all previously produced evidence. Every agent returns a standardized agent output and evidence record. The orchestrator validates that record, stores it, and uses it to determine the next stage and final result.

```text
Unit and Organization
        │
        ▼
   Orchestrator
        │
        ├── Receiving
        ├── Prep or Pack
        ├── Returns
        └── Recovery
                │
                ▼
        Workflow State + Evidence + Final Outcome
```

All handoffs pass through the orchestrator. Agents do not set workflow state or call other agents directly.

## Technology Stack

### Backend

- Python 3.11+
- FastAPI
- Uvicorn
- Pydantic Settings
- HTTPX
- JSON Schema
- OpenAI-compatible and Groq-compatible vision integrations
- Pytest

### Frontend

- Next.js
- React
- TypeScript
- Tailwind CSS
- Framer Motion
- Lucide React
- Three.js

### Storage and Deployment

- File-based workflow and evidence storage
- In-memory store for tests
- Vercel deployment support
- Render deployment blueprint
- Supabase SQL schema

## Repository Structure

```text
cube-round3-pod-main/
├── agents/                 # Receiving, prep, pack, returns, and recovery agents
├── orchestration/          # Workflow engine, routing, API, storage, and CLI
├── shared/                 # Schemas, contracts, validation, and utilities
├── ui/                     # FastAPI test UI and operator tools
├── web/                    # Next.js frontend
├── tests/                  # Integration and end-to-end test suites
├── data/                   # Sample data, expected outcomes, and input captures
├── examples/               # Happy, uncertain, failure, and end-to-end examples
├── docs/                   # Build notes and architectural decisions
├── app.py                  # Vercel FastAPI entry point
├── Makefile                # Setup, testing, execution, and serving commands
├── requirements.txt        # Python dependencies
└── render.yaml             # Render deployment configuration
```

Submission materials are kept in [`docs/submission-materials/`](docs/submission-materials/), separate from the source tree.

## Agent Responsibilities

| Stage | Responsibility |
|---|---|
| Receiving | Inspects inbound product information and determines whether the unit was received correctly |
| Prep | Handles compliance, catalog, or preparation decisions for FBA and applicable units |
| Pack | Handles merchant-fulfilled or 3PL packing requirements |
| Returns | Evaluates returned-unit conditions and determines disposition |
| Recovery | Reviews accumulated evidence and recommends the appropriate recovery or claim outcome |

The bundled agents are organiser stubs that replay synthetic Round 2 CSV data. They provide the infrastructure required to test orchestration, routing, evidence, failures, and user overrides before real agent implementations are connected.

## Installation

### Prerequisites

- Python 3.11 or newer
- Node.js and npm
- Make, on systems that support Make commands

### Backend Setup

From the application directory:

```bash
cd cube-round3-pod-main
make setup
```

This creates a `.venv`, installs the Python dependencies, and creates `.env` from `.env.example`.

For manual setup:

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env
```

On Windows PowerShell, use:

```powershell
python -m venv .venv
.venv\Scripts\pip.exe install -r requirements.txt
Copy-Item .env.example .env
```

## Environment Configuration

Copy `.env.example` to `.env`, then configure the variables required by your deployment or custom agents.

| Variable | Purpose |
|---|---|
| `ORCH_MODE` | Forces every agent to run in `inproc` or `http` mode |
| `ORCH_FLOW` | Selects an alternative workflow flow file |
| `OUT_DIR` | Directory for workflow state and evidence files |
| `DATA_DIR` | Root directory for sample data |
| `INPUT_DIR` | Root directory for per-stage capture files |
| `LOG_LEVEL` | Logging level |
| `LOG_FORMAT` | Logging format |
| `VLM_API_KEY` | API key for the configured vision provider |
| `VLM_BASE_URL` | OpenAI-compatible vision provider endpoint |
| `VLM_MODEL_GROQ` | Vision model name |

Stage HTTP endpoints can be configured with `RECEIVING_URL`, `PREP_URL`, `PACK_URL`, `RETURNS_URL`, and `RECOVERY_URL`.

Never commit a populated `.env` file or API key.

## Running the System

### Run all sample workflows

```bash
make run
```

Workflow state and evidence are written beneath `out/workflows/` and `out/evidence/`.

### Run one workflow

```bash
make case UNIT=UNIT-0014 ORG=org_demo_alpha
```

### Start the orchestrator API

```bash
make serve
```

The API will be available at `http://localhost:8100`.

### Run Tests

```bash
make test
```

Run only the end-to-end suite:

```bash
make e2e
```

On Windows, activate the virtual environment and run:

```powershell
.venv\Scripts\python.exe -m pytest
```

## API Overview

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/health` | Reports orchestrator and agent availability |
| `POST` | `/workflows` | Starts or continues a workflow |
| `GET` | `/workflows/{id}` | Returns workflow state |
| `GET` | `/workflows/{id}/evidence` | Returns workflow state and all evidence records |
| `POST` | `/workflows/{id}/resume` | Resumes a halted or failed workflow |
| `POST` | `/workflows/{id}/overrides` | Applies a human or rule-based evidence override |

Example:

```bash
curl -X POST http://localhost:8100/workflows \
  -H "Content-Type: application/json" \
  -d '{"org_id":"org_demo_alpha","unit_id":"UNIT-0014"}'
```

The starter API does not include authentication. Add authentication and authorization before exposing it publicly.

## Running an Agent Service

An agent can also run as an independent HTTP service:

```bash
.venv/bin/uvicorn agents.prep.app:app --port 8102
curl http://localhost:8102/health
```

Set the agent manifest to HTTP mode to route orchestration traffic to the service.

## Test UI and Web Frontend

### FastAPI Test UI

```bash
.venv/bin/python -m ui.server
```

Open `http://127.0.0.1:8200`.

The UI provides:

- Individual-stage execution
- Full pipeline execution
- Capture upload and management
- Run history
- Evidence tracing
- Human override controls
- Catalog matching
- IP camera capture support

### Next.js Frontend

```bash
cd cube-round3-pod-main/ui/experiments/shyam-web
npm install
npm run dev
```

Open `http://localhost:3000`. The backend must be running before frontend API requests are made.

Alternatively, from the repository application root:

```bash
cd cube-round3-pod-main
npm install
npm run dev
```

## Evidence and Workflow Model

Evidence records are immutable and content-addressed. If the same record ID is written with different content, the store rejects the operation.

Workflow status is derived from evidence and stage results rather than being assigned directly by agents. Supported statuses include:

- `PENDING`
- `IN_PROGRESS`
- `COMPLETED`
- `FAILED`
- `BLOCKED`
- `RECOVERY_REQUIRED`

Final outcomes include:

- `CLEAN`
- `CLAIM_RECOMMENDED`
- `EXCEPTION`
- `NEEDS_REVIEW`
- `INCOMPLETE`

A complete workflow stores transitions, evidence references, overrides, timestamps, stage results, errors, and the final outcome.

## Deployment

### Render

The included `render.yaml` defines a Python FastAPI backend on Render. Configure the secret environment variables in the Render dashboard before deployment:

- `VLM_API_KEY`
- `VLM_MODEL_GROQ`

The default start command is:

```bash
uvicorn app:app --host 0.0.0.0 --port $PORT
```

### Vercel

The root `app.py` exposes the UI server application as `app`, allowing compatible Python serverless deployments to serve it.

The Next.js frontend can point to a deployed backend through `POD_BACKEND_URL`.

## Documentation

Detailed guides are included inside `cube-round3-pod-main/`:

- `START-HERE.md` — first steps
- `ARCHITECTURE.md` — system design
- `ORCHESTRATION-GUIDE.md` — workflow behavior
- `INTEGRATION-GUIDE.md` — agent integration
- `EVIDENCE-CONTRACT.md` — evidence requirements
- `PARTICIPANT-GUIDE.md` — implementation guidance
- `DEMO-GUIDE.md` — demonstration instructions
- `FAQ.md` — common questions
- `SUBMISSION-GUIDE.md` — submission checklist

## Contributing

1. Create a feature branch.
2. Implement or update agent behavior in `agents/<stage>/`.
3. Update shared contracts or schemas when the evidence format changes.
4. Add integration or end-to-end tests in `tests/`.
5. Document architectural decisions in `docs/decisions.md`.
6. Run the complete test suite before submitting.

## License

No license is currently included in this repository. Add a license file before distributing or reusing the project publicly.
