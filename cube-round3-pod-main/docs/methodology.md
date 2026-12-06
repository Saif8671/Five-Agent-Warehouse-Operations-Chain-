# Methodology — Warehouse Fulfilment Chain

**Author:** Saif ur Rahman

## 1. Design Philosophy: AI Observes, Rules Decide

Traditional VLM pipelines ask a model to directly output `PASS` or `FAIL`, which introduces non-determinism and silent hallucinations on blurry or occluded warehouse photos. This project separates perception from policy:

1. **Perception Layer (VLM):** Receives warehouse photographs and a strict JSON schema prompt. It is instructed to report only what is literally visible (counts, label text, damage indicators, visibility, and confidence `0.0–1.0` or `low/medium/high`).
2. **Decision Layer (Deterministic Rules):** Applies explicit confidence thresholds and domain clauses (e.g., `CONF_MIN = 0.70` in Receiving; `T_PRESENT = 0.70`, `T_COUNT = 0.75` in Pack; `RULE_CLAUSES` in Prep) to map observations to `PASS`, `FAIL`, or `UNCERTAIN`.

## 2. Fail-Open Uncertainty & Human Overrides

- **Never Fabricate Verdicts:** When `VLM_API_KEY` is missing on live photo inputs, or an image is unreadable/occluded, agents emit `UNCERTAIN` or a `pending` record (`model_error` / `poor_image` / `occluded`) rather than guessing.
- **Non-Blocking Continuation:** Under `on_uncertain: "continue"`, the orchestrator records the `BLOCKED` / `NEEDS_REVIEW` state while continuing downstream stages so later evidence is still captured.
- **Immutable Evidence + Overrides:** Human operators resolve `UNCERTAIN` records by appending an override entry (`context.overrides`) referencing the original `record_id`. Downstream agents (e.g., Recovery) use `effective_verdict()` so the latest override governs without mutating historical evidence.

## 3. Conditional Workflow Routing

Defined in `orchestration/flow.json` (`standard-v1`):
1. **Receiving** runs for every unit.
2. **Prep** runs only when `route == "fba"` (Amazon-fulfilled prep compliance).
3. **Pack** runs only when `route == "mfn"` (merchant-fulfilled open-box audit).
4. **Returns** runs only when `returned == true`.
5. **Recovery** runs last for every unit, cross-examining fee lines against `previous_evidence`.

## 4. Verification & Contract Enforcement

Every agent output passes through `orchestration/orchestrator.py`:
- JSON Schema Draft 2020-12 validation (`shared/schemas/agent-output.schema.json`).
- Tenant isolation check (`subject.org_id` must match; cross-tenant requests raise `LookupError` → HTTP `404` / `AgentRejected`).
- SHA-256 `content_hash` verification to detect tampered evidence payloads.
