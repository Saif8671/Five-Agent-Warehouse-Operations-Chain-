# System Architecture — Warehouse Fulfilment Chain

**Author:** Saif ur Rahman

## 1. Architectural Overview

The **Warehouse Fulfilment Chain** follows an **Evidence-First, Orchestrator-Owned State** architecture. Five independent domain agents communicate exclusively through the central orchestrator (`orchestration/orchestrator.py`) using a strict JSON Schema v1.0 contract (`shared/schemas/`).

- **Single State Owner:** Agents never mutate workflow state; they return an `AgentOutput` containing an immutable `EvidenceRecord` and a `next_step_recommendation`.
- **AI Observes, Rules Decide:** Vision-Language Models (VLMs) are restricted to literal visual observation. Deterministic Python rule engines convert observations into `PASS`, `FAIL`, or `UNCERTAIN` verdicts.
- **Transport Agnostic:** Each agent exposes both an in-process `handle(request)` Python function (`mode: "inproc"`) and a FastAPI HTTP service (`GET /health`, `POST /run`, `mode: "http"`), managed by `orchestration/clients.py`.

## 2. Five-Agent Interaction Diagram

```mermaid
flowchart TD
    Input["Case + Captures (data/input/&lt;unit_id&gt;/&lt;stage&gt;/)"] --> Orch["Orchestrator (orchestrator.py)"]
    
    subgraph Agents["Five Specialized Agents (inproc or HTTP)"]
        RCV["1. Receiving Manager\n(agents/receiving/app.py)"]
        PRP["2. Prep Manager\n(agents/prep/app.py)"]
        PCK["3. Pack Manager\n(agents/pack/app.py)"]
        RTN["4. Returns Manager\n(agents/returns/app.py)"]
        RCY["5. Recovery Manager\n(agents/recovery/app.py)"]
    end

    Orch -->|"Step 1: Always"| RCV
    RCV -->|"EvidenceRecord + hash"| Orch
    Orch -->|"Step 2a: when route == 'fba'"| PRP
    Orch -->|"Step 2b: when route == 'mfn'"| PCK
    PRP -->|"EvidenceRecord + hash"| Orch
    PCK -->|"EvidenceRecord + hash"| Orch
    Orch -->|"Step 3: when returned == true"| RTN
    RTN -->|"EvidenceRecord + hash"| Orch
    Orch -->|"Step 4: Always (with all previous_evidence + overrides)"| RCY
    RCY -->|"Charge verdicts + claimable_usd"| Orch

    Orch --> Store["Evidence &amp; Workflow Store (out/workflows/, out/evidence/)"]
    Orch --> Rollup["State &amp; Outcome Rollup (rollup.py)"]
    Rollup --> Final["Final Outcome: CLEAN / EXCEPTION / NEEDS_REVIEW / CLAIM_RECOMMENDED / INCOMPLETE"]
```

## 3. Core Components

| Module | Responsibility |
|---|---|
| `orchestration/orchestrator.py` | Conditional routing (`flow.json`), input discovery, retries, schema & hash validation, audit trail (`transitions`). |
| `orchestration/clients.py` | `InProcClient` and `HttpClient` (`agent.json` mode switching, proxy-safe local HTTP). |
| `orchestration/rollup.py` | Pure functions deriving `status` (`COMPLETED`, `BLOCKED`, `FAILED`) and `final_outcome` from evidence + overrides. |
| `shared/utils/records.py` | Canonical builders for `EvidenceRecord`, `AgentOutput`, `check()`, and `pending_output()`. |
| `shared/utils/hashing.py` | SHA-256 `content_hash` computation and tamper detection (`verify()`). |
| `shared/utils/groq_vision.py` | Shared OpenAI-compatible VLM client with image validation, LRU caching, and backoff retries. |
| `ui/server.py` & `web/` | FastAPI inspection backend and Next.js visualization frontend. |
