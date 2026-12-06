# Future Scope

**Author:** Saif ur Rahman

1. **Physical Weight & Dimension Sensor Integration (`F-07`):**
   Connect digital dock scales and 3D dimensioning cameras to the Receiving and Prep agents (`payload.measurements`) so Recovery can automatically audit `fulfilment_fee_weight_tier` charges instead of marking them `SILENT`.

2. **Database-Backed Persistence & Multi-Warehouse Scaling:**
   Replace local JSON file storage (`out/`) with PostgreSQL / Supabase (using the schema in `supabase_schema.sql`) and an async task queue (e.g., Redis/Celery) for concurrent multi-warehouse processing.

3. **Automated Marketplace Dispute Submission:**
   Integrate Amazon SP-API / 3PL billing APIs to automatically package `EvidenceRecord` bundles and submit reimbursement claims for `CLAIM_RECOMMENDED` outcomes.

4. **On-Premise / Edge VLM Deployment:**
   Fine-tune a compact open-weight Vision-Language Model (e.g., Qwen2-VL / Llama-Vision quantized) for local GPU inference at warehouse docks, eliminating external API latency and per-image costs.

5. **Role-Based Access Control (RBAC) & Operator Dashboard:**
   Extend the Next.js frontend (`web/`) with authenticated operator queues for one-click resolution of `NEEDS_REVIEW` / `UNCERTAIN` workflows and override audit logs.
