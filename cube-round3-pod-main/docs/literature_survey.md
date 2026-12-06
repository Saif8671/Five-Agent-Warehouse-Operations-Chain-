# Literature Survey — Warehouse Fulfilment Chain

**Author:** Saif ur Rahman  
**Status:** Draft (replace `[Citation Placeholder]` entries with your verified academic references before final submission)

---

## 1. Multi-Agent Systems in Supply Chain & Warehouse Automation

- **Summary:** Multi-agent architectures decompose complex logistics workflows (receiving, inventory prep, packing, reverse logistics) into autonomous, specialized decision units coordinated by a central orchestrator or message bus.
- **Relevance:** Directly motivates splitting the fulfilment pipeline into 5 contract-bound agents rather than a monolithic script.
- **Reference:** `[Citation Placeholder 1: Author(s), Year, Title, Journal/Conference — Multi-Agent Systems in Warehouse/Supply Chain Management]`

## 2. Vision-Language Models (VLMs) for Visual Inspection & Quality Control

- **Summary:** Modern multimodal LLMs/VLMs enable zero-shot and few-shot visual defect detection, barcode/label OCR, and item counting without task-specific CNN retraining. However, unconstrained VLM outputs suffer from hallucination under occlusion or poor lighting.
- **Relevance:** Motivates the **"AI observes, rules decide"** pattern used in Receiving, Prep, Pack, and Returns, where the VLM only emits literal observations with confidence scores.
- **Reference:** `[Citation Placeholder 2: Author(s), Year, Title, Journal/Conference — Vision-Language Models for Industrial/Warehouse Visual Inspection]`

## 3. Neuro-Symbolic & Rule-Grounded AI Pipelines

- **Summary:** Combining neural perception (VLMs) with deterministic symbolic rule engines yields auditable, reproducible decisions and explicit uncertainty (`UNCERTAIN`) abstention when confidence thresholds are not met.
- **Relevance:** Matches the deterministic rules engines in `agents/prep/rules.py`, `agents/pack/app.py`, and `agents/recovery/app.py`.
- **Reference:** `[Citation Placeholder 3: Author(s), Year, Title, Journal/Conference — Neuro-Symbolic AI / Abstention & Confidence Calibration]`

## 4. Reverse Logistics & Automated Marketplace Fee Reconciliation

- **Summary:** E-commerce returns inspection and 3PL/marketplace fee auditing (e.g., FBA inbound defect fees, weight-tier overcharges) require tamper-evident, timestamped provenance linking physical inspection records to financial claims.
- **Relevance:** Motivates the SHA-256 content-hashed `EvidenceRecord` chain and the Recovery Manager's `CONTRADICTS` / `SUPPORTS` / `SILENT` classification.
- **Reference:** `[Citation Placeholder 4: Author(s), Year, Title, Journal/Conference — Reverse Logistics & E-Commerce Fraud/Fee Recovery]`

## 5. Comparative Summary

| Approach | End-to-End LLM | Traditional CV (YOLO/OCR) | Warehouse Fulfilment Chain (Ours) |
|---|---|---|---|
| **Adaptability to new SKUs** | High | Low (retraining needed) | High (zero-shot VLM observation) |
| **Decision Auditability** | Low (black-box) | Medium | High (deterministic rules + SHA-256 evidence) |
| **Uncertainty Handling** | Often hallucinates | Threshold-based | Explicit `UNCERTAIN` + human override |
| **Cross-Stage Provenance** | None | Siloed | Unified `previous_evidence` chain |
