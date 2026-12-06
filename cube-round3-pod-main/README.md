# Warehouse Fulfilment Chain

**An Evidence-First Multi-Agent AI System for End-to-End E-Commerce Warehouse Operations and Fee Recovery**

**Author:** Saif ur Rahman  
**Project Type:** Final Year Project (B.Tech / B.E.)  
**License:** MIT (see [`LICENSE`](LICENSE))

---

## Abstract

E-commerce sellers and third-party logistics (3PL) warehouses lose significant revenue to unverified inbound discrepancies, FBA preparation defects, mispacked merchant-fulfilled orders, fraudulent or incomplete customer returns, and uncontested marketplace fee adjustments. **Warehouse Fulfilment Chain** is a multi-agent AI orchestration system that connects five specialized operational agents—**Receiving**, **Prep**, **Pack**, **Returns**, and **Recovery**—through a single immutable evidence contract and a deterministic state-machine orchestrator. Each vision-enabled agent follows an **"AI observes, rules decide"** architecture: a Vision-Language Model (VLM) extracts structured, literal visual observations from warehouse photographs, while deterministic rule engines convert those observations into auditable `PASS` / `FAIL` / `UNCERTAIN` verdicts. Every stage produces a cryptographically hashed Evidence Record that is passed downstream, enabling the Recovery Manager to cross-examine marketplace fee charges against upstream operational proof and recommend evidence-backed reimbursement claims.

---

## Problem Statement

Modern warehouse fulfilment pipelines suffer from fragmented tooling across inbound receiving, FBA prep, outbound packing, reverse logistics, and financial reconciliation:

1. **Siloed Decisions:** Each stage operates independently without sharing verifiable upstream evidence downstream.
2. **Unreliable Black-Box AI:** End-to-end LLM prompts that directly output pass/fail decisions hallucinate verdicts when images are blurry, occluded, or missing.
3. **Uncontested Marketplace Fees:** Sellers cannot challenge erroneous `inbound_defect_fee` or `refund_issued_item_not_returned` charges without timestamped, tamper-evident operational proof.
4. **Silent Failure Modes:** Traditional pipelines either crash on missing data or silently fabricate defaults instead of surfacing `UNCERTAIN` states for human review.

---

## Objectives

- Design and implement a unified **5-agent orchestration pipeline** (`Receiving → Prep / Pack → Returns → Recovery`) governed by JSON Schema v1.0 contracts.
- Separate **visual perception** (OpenAI-compatible VLM) from **decision logic** (deterministic rules engines) so identical observations always produce identical verdicts.
- Enforce **fail-open uncertainty handling** (`UNCERTAIN` with `needs_human` and human override support) and **SHA-256 content-hashed evidence immutability**.
- Support **multi-tenant isolation** (`org_id` scoping), **in-process and HTTP microservice execution**, and an interactive **FastAPI + Next.js** inspection interface.
- Validate the system end-to-end with unit, integration, contract, and HTTP tests.

---

## Features

- **5 Specialized Agents:** Receiving, Prep, Pack, Returns, and Recovery, each runnable in-process (`inproc`) or as an independent FastAPI microservice (`http`).
- **Conditional Routing:** `orchestration/flow.json` routes FBA units through Prep, MFN/3PL units through Pack, and returned units through Returns, recording explicit `skipped` reasons.
- **Immutable Evidence Chain:** Every stage output is validated against `shared/schemas/agent-output.schema.json` and `evidence.schema.json`, verified via SHA-256 `content_hash`, and passed forward in `previous_evidence`.
- **Human-in-the-Loop Overrides:** Operators can override `UNCERTAIN` or disputed verdicts; overrides are appended without mutating original evidence and honoured downstream.
- **VLM Cost & Reliability Controls:** Shared `groq_vision.py` utility with image validation, LRU request caching, exponential backoff retries, and per-call usage logging.
- **Offline CSV Replay Mode:** All 5 agents support deterministic replay on synthetic Round 2 warehouse datasets (`data/sample/`) when no live photos or API key are supplied.

---

## System Architecture

```mermaid
flowchart LR
    Case["Unit Case + Captures"] --> Orch["Orchestrator (orchestration/orchestrator.py)"]
    Orch --> RCV["1. Receiving Manager"]
    RCV -->|"route == fba"| PRP["2. Prep Manager"]
    RCV -->|"route == mfn"| PCK["3. Pack Manager"]
    PRP -->|"returned == true"| RTN["4. Returns Manager"]
    PCK -->|"returned == true"| RTN
    PRP -->|"returned == false"| RCY["5. Recovery Manager"]
    PCK -->|"returned == false"| RCY
    RTN --> RCY
    RCY --> Rollup["Rollup & Final Outcome (rollup.py)"]
    Orch <-->|"Evidence Records + Overrides"| Rollup
```

Detailed diagrams and contracts are available in [`docs/architecture.md`](docs/architecture.md) and [`EVIDENCE-CONTRACT.md`](EVIDENCE-CONTRACT.md).

---

## Tech Stack

| Layer | Technology |
|---|---|
| **Language** | Python 3.11+ |
| **API & Microservices** | FastAPI `0.115.6`, Uvicorn `0.34.0`, HTTPX `0.28.1` |
| **Schema & Validation** | JSON Schema Draft 2020-12 (`jsonschema 4.25.1`, `referencing 0.37.0`), Pydantic Settings `2.7.0` |
| **Vision-Language Model** | OpenAI-compatible VLM API (Groq default via `openai 1.58.1` / `httpx`), `tenacity 8.5.0` |
| **Frontend / UI** | Next.js (`web/`), FastAPI static test UI (`ui/`) |
| **Testing** | Pytest `8.3.4` (unit, integration, contract, e2e, HTTP) |

---

## Agent Descriptions

### 1. Receiving Manager (`agents/receiving/app.py`)
- **Role:** Inbound dock inspection at PO-line scope.
- **Inputs:** `AgentInput` with inbound carton/unit photos (`data/input/<subject_id>/receiving/`).
- **Checks:** `identity_match`, `carton_count`, `quantity`, `carton_damage`, `unit_damage`, `quality_flags`.
- **Outcomes:** `accept`, `accept_with_exceptions`, `pending_review`.

### 2. Prep Manager (`agents/prep/app.py`, `rules.py`, `vision.py`)
- **Role:** FBA preparation compliance verification (`route == "fba"`).
- **Inputs:** Unit prep photos + product prep requirements (`product.json` or case context).
- **Checks:** `polybag_present`, `suffocation_warning`, `fnsku_label_placement`, `fnsku_text_match`, `original_barcode_covered`, `expiry_date`, `handling_marks`.
- **Outcomes:** `compliant`, `non_compliant`, `pending_review`.

### 3. Pack Manager (`agents/pack/app.py`)
- **Role:** Open-box outbound pack audit for merchant-fulfilled orders (`route == "mfn"`).
- **Inputs:** Open-box photos + expected `order_lines` (SKUs and quantities).
- **Checks:** `photo_quality`, `line_presence_<sku>`, `line_quantity_<sku>`, `unlisted_items` (thresholded via `T_PRESENT`, `T_COUNT`, `T_EXTRA`, `T_EXTRA_UNSURE`).
- **Outcomes:** `seal`, `stop_and_fix`, `pending_review`.

### 4. Returns Manager (`agents/returns/app.py`, `core/rtn/`)
- **Role:** Reverse-logistics inspection (`returned == true`) comparing `reference_*` and `returned_*` photos.
- **Inputs:** Reference catalogue images + returned item images + expected parts list.
- **Checks:** `identity`, `completeness` (gated by `gate_completeness`), `condition` (Amazon condition scale), `packaging`.
- **Outcomes:** Disposition (`restock`, `repack`, `refurbish`, `liquidate`, `dispose`, `pending_review`).

### 5. Recovery Manager (`agents/recovery/app.py`)
- **Role:** Financial reconciliation and fee-dispute agent.
- **Inputs:** Marketplace fee lines (`fee_report_sample.csv` or request inputs) + all `previous_evidence` + `context.overrides`.
- **Logic:** Classifies each charge (`inbound_defect_fee`, `refund_issued_item_not_returned`, `fulfilment_fee_weight_tier`, `lost_inbound`) as `CONTRADICTS` (`FAIL` — claimable), `SUPPORTS` (`PASS`), or `SILENT` (`UNCERTAIN`).
- **Outcomes:** `claim_recommended` (with `claimable_usd`), `insufficient_evidence`, `no_claim`.

---

## Installation

Requires **Python 3.11+** (and Node.js 18+ if running the `web/` Next.js frontend).

```powershell
# 1. Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\Activate.ps1

# 2. Install pinned Python dependencies
pip install -r requirements.txt

# 3. Configure environment variables
Copy-Item .env.example .env
# Edit .env and set VLM_API_KEY and VLM_MODEL_GROQ for live vision inference
```

---

## Usage

### Run the Full Sample Pipeline (100 Units)
```powershell
python -m orchestration.run --all
```
Outputs workflow states to `out/workflows/*.json` and evidence records to `out/evidence/*.json`.

### Run a Single Unit
```powershell
python -m orchestration.run --unit UNIT-0014 --org org_demo_alpha
```

### Run the Test Suite
```powershell
pytest
```

### Run the Orchestrator API & Test UI
```powershell
# Orchestrator FastAPI service (port 8100)
uvicorn orchestration.api:app --port 8100

# Pod Test UI backend (port 8200)
python -m ui.server

# Next.js frontend (port 3000, in web/)
npm install --prefix web
npm run dev --prefix web
```

---

## Sample Outputs

Running `UNIT-0014` (`route="fba"`, `returned=true`):
```text
Receiving  RCV-0014       accept              PASS
Prep       PRP-0014       compliant           PASS
Pack       (skipped)      route='fba' not in ['mfn']
Returns    RTN-0014       liquidate           PASS
Recovery   RCY-UNIT-0014  claim_recommended   FAIL
             • inbound_defect_fee  $2.00  CONTRADICTS (cites PRP-0014)
             • weight-tier fee     $4.75  SILENT (no measured weight upstream)
Workflow Status: COMPLETED | Final Outcome: CLAIM_RECOMMENDED ($2.00)
```

---

## Results

- **100-Unit Sample Batch (`python -m orchestration.run --all`):**
  - `COMPLETED`: 36 workflows | `BLOCKED`: 63 workflows | `FAILED`: 1 workflow
  - Final outcomes: `EXCEPTION=47`, `NEEDS_REVIEW=33`, `CLEAN=19`, `INCOMPLETE=1`
- **Automated Test Suite (`pytest`):** All unit, integration, contract, example, and HTTP tests verified passing.

See [`docs/testing_and_results.md`](docs/testing_and_results.md) for detailed test matrices and observed outputs.

---

## Limitations

- **No Physical Weight/Dimension Sensors:** Upstream agents are camera-only; `fulfilment_fee_weight_tier` charges remain `SILENT` (`UNCERTAIN`) unless external scale data is supplied (`F-07`).
- **VLM API Dependency for Live Photos:** Live image analysis requires an external OpenAI-compatible VLM endpoint (`VLM_API_KEY`, `VLM_MODEL_GROQ`). Without a key, units with live photos fail open to `pending` (Receiving/Returns) or `UNCERTAIN` (Prep) rather than guessing.
- **In-Memory / JSON File Persistence:** Default workflow and evidence storage uses local JSON files (`out/`) and `MemoryStore` rather than a distributed database.

---

## Future Scope

- Integrate IoT weight scales and dimensioning cameras at Receiving/Prep to resolve `fulfilment_fee_weight_tier` disputes (`F-07`).
- Persist workflow state and evidence records in PostgreSQL/Supabase (`supabase_schema.sql`) for multi-warehouse concurrency.
- Add automated marketplace dispute filing (Amazon SP-API) for `CLAIM_RECOMMENDED` outcomes.
- Fine-tune lightweight on-premise Vision-Language Models for zero-latency, offline dock inference.

See [`docs/future_scope.md`](docs/future_scope.md) for the full roadmap.

---

## License

This project is licensed under the **MIT License** — see [`LICENSE`](LICENSE) for details.
