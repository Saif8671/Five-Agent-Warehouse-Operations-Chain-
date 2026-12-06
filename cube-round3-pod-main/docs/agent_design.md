# Agent Design Specification

**Author:** Saif ur Rahman

All five agents implement `handle(request: dict) -> dict` conforming to `agent-input.schema.json` and `agent-output.schema.json`.

---

## 1. Receiving Manager (`agents/receiving/app.py`)
- **Role:** Inbound dock verification at PO-line scope.
- **Prompt Design (`rcv-obs-v1`):** One VLM call per photo (up to 12) asking for literal observation of `photo_usable`, `photo_shows`, `product_match`, `cartons_visible`, `units_visible`, `carton_damage`, `unit_damage`, and `quality_issues`.
- **Tools / Modules:** `httpx`, `shared.utils.groq_vision` (cache + image validation), `shared.utils.sample_data`.
- **Inputs:** `subject`, `inputs[]` (images under `data/input/<subject_id>/receiving/`).
- **Outputs:** 6 checks (`identity_match`, `carton_count`, `quantity`, `carton_damage`, `unit_damage`, `quality_flags`); outcomes `accept`, `accept_with_exceptions`, `pending_review`.

## 2. Prep Manager (`agents/prep/app.py`, `rules.py`, `vision.py`)
- **Role:** FBA preparation compliance (`route == "fba"`).
- **Prompt Design (`prep-obs-v1`):** Batches up to 3 photos per VLM call; requests `photo_quality`, literal `label_text_read` (FNSKU transcription), and per-check `met` / `not_met` / `cant_tell` observations.
- **Tools / Modules:** `shared.utils.groq_vision`, `agents.prep.rules` (`CHECK_CATALOG`, `RULE_CLAUSES`).
- **Inputs:** `subject`, `inputs[]` (prep photos), `product.json` or `context.case`.
- **Outputs:** Applicable checks (`polybag_present`, `suffocation_warning`, `fnsku_label_placement`, `fnsku_text_match`, `original_barcode_covered`, `expiry_date`, `handling_marks`); outcomes `compliant`, `non_compliant`, `pending_review`.

## 3. Pack Manager (`agents/pack/app.py`)
- **Role:** Open-box outbound pack verification (`route == "mfn"`).
- **Prompt Design (`pack-audit.v1`):** Batches up to `VLM_MAX_IMAGES` (3) photos; reports `photo_assessment`, per-SKU `matched_item_visible`, `observed_qty`, `visibility`, `count_confidence`, and `unlisted_items`.
- **Tools / Modules:** `shared.utils.groq_vision`, deterministic `_evaluate()` with env-configurable thresholds (`T_PRESENT`, `T_COUNT`, `T_EXTRA`, `T_EXTRA_UNSURE`).
- **Inputs:** `subject`, `inputs[]` (open-box photos), `context.case.order_lines`.
- **Outputs:** `photo_quality`, `line_presence_<sku>`, `line_quantity_<sku>`, `unlisted_items`; outcomes `seal`, `stop_and_fix`, `pending_review`.

## 4. Returns Manager (`agents/returns/app.py`, `core/rtn/`)
- **Role:** Reverse-logistics inspection (`returned == true`).
- **Prompt Design (`rtn-vlm.v1`):** One batched VLM call comparing `reference_*` catalogue photos against `returned_*` photos via `RTNPipeline`.
- **Tools / Modules:** `openai`, `pydantic-settings`, `tenacity`, `gate_completeness()`, `amazon_condition_scale.json`.
- **Inputs:** `subject`, `inputs[]` (`reference_*` and `returned_*` images), expected `parts_list`.
- **Outputs:** `identity`, `completeness`, `condition`, `packaging`; disposition outcomes (`restock`, `repack`, `refurbish`, `liquidate`, `dispose`, `pending_review`).

## 5. Recovery Manager (`agents/recovery/app.py`)
- **Role:** Financial reconciliation and fee-dispute recommendation.
- **Prompt Design:** Optional single batched review call via `groq_vision.complete()` instructing the model never to invent evidence; deterministic `_position()` decides every charge.
- **Tools / Modules:** `shared.utils.sample_data.fee_lines()`, `shared.utils.stubs.effective_verdict()`.
- **Inputs:** Fee report rows (`inputs` or `fee_report_sample.csv`) + `previous_evidence[]` + `context.overrides[]`.
- **Outputs:** Per-charge verdicts (`CONTRADICTS`→`FAIL`, `SUPPORTS`→`PASS`, `SILENT`→`UNCERTAIN`), `payload.claimable_usd`; outcomes `claim_recommended`, `insufficient_evidence`, `no_claim`.
