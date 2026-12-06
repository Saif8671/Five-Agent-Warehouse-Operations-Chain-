# Testing and Results

**Author:** Saif ur Rahman

## 1. Test Suite Architecture

| Layer | Location | Scope |
|---|---|---|
| **Unit Tests** | `tests/unit/test_agents.py`, `agents/returns/tests/test_adapter.py` | Individual agent `handle()`, deterministic rules, schema validation, and tenant isolation (`LookupError`). |
| **Integration Tests** | `tests/integration/test_agent_contracts.py`, `tests/integration/test_workflow_state.py` | Contract compliance across all 5 agents, failure/tamper rejection, retry/resume, and human overrides. |
| **End-to-End Tests** | `tests/e2e/test_end_to_end.py`, `tests/e2e/test_examples.py` | Full 100-unit workflow execution, claim evidence citations, and canonical example verification. |
| **HTTP Microservice Tests** | `tests/e2e/test_http.py` | Live Uvicorn `/health` and `/run` endpoints, HTTP `422`/`404` status codes, and unreachable-agent handling. |

## 2. Observed Test Results

After fixing Prep's offline CSV-replay fallback, isolating `INPUT_DIR` in `tests/conftest.py` for deterministic offline runs, and bypassing local proxy interference in `orchestration/clients.py`:

- **Command:** `pytest`
- **Scope:** Full test suite (`tests/unit/`, `tests/integration/`, `tests/e2e/`)
- **Result:** `97 passed, 1 skipped` (98 collected).

## 3. Observed End-to-End Pipeline Results (100 Sample Units)

- **Command:** `python -m orchestration.run --all`
- **Flow:** `orchestration/flow.json` (`standard-v1`)
- **Total Workflows Executed:** `100` (written to `out/workflows/` and `out/evidence/`)
- **Workflow Status Distribution:**
  - `COMPLETED`: 36
  - `BLOCKED`: 63
  - `FAILED`: 1
- **Final Outcome Distribution:**
  - `EXCEPTION`: 47
  - `NEEDS_REVIEW`: 33
  - `CLEAN`: 19
  - `INCOMPLETE`: 1

## 4. Sample Canonical Case (`UNIT-0014`)

- **Route:** `fba`, **Returned:** `true`
- **Receiving (`RCV-0014`):** `accept` (`PASS`)
- **Prep (`PRP-0014`):** `compliant` (`PASS`)
- **Pack:** `skipped` (`route='fba' not in ['mfn']`)
- **Returns (`RTN-0014`):** `liquidate` (`PASS`)
- **Recovery (`RCY-UNIT-0014`):** `claim_recommended` (`FAIL`) — `inbound_defect_fee` (\$2.00) marked `CONTRADICTS` citing `PRP-0014`; `fulfilment_fee_weight_tier` (\$4.75) marked `SILENT` due to absent upstream weight measurements.
