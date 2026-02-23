# EFCC Financial Statement Investigation Platform
## Secure Product + Technical Blueprint (Implementation-Ready)

## 1) Objective and Outcome
Build a secure, evidence-grade web application for EFCC investigators to ingest bank statements in Excel/CSV/PDF, standardize transaction records, detect suspicious financial behavior, and generate court-ready reports with full auditability.

Success outcomes:
- Reduce manual statement analysis time by at least 60%.
- Increase suspicious-pattern detection consistency across investigators.
- Preserve chain-of-custody and defensibility for every uploaded record and generated report.

---

## 2) Primary Users and Access Model

### Roles
- **Investigator**: upload statements, run analysis, annotate evidence, draft reports.
- **Case Supervisor**: review findings, approve/reject reports, reassign case tasks.
- **Forensic Analyst**: manage parser templates, tune detection thresholds/models.
- **Compliance Officer**: read-only access to logs/compliance dashboards.
- **System Admin**: user/role management, keys/configuration, retention controls.

### Authorization Requirements
- RBAC baseline + case-scoped ABAC policy.
- Least privilege by default.
- Sensitive-data masking for unauthorized roles.
- Explicit permission gates for export and report-generation actions.

---

## 3) End-to-End Workflow
1. Create case and assign investigators.
2. Upload statement files (Excel/CSV/PDF).
3. Validate file type/signature, virus-scan, hash, store raw artifact.
4. Parse file using bank template + fallback extractor.
5. Normalize transactions to canonical schema.
6. Deduplicate and flag uncertain rows for review.
7. Run rules engine (+ optional ML anomaly scoring).
8. Review alerts, annotate evidence, filter/search transactions.
9. Generate signed PDF/Word report + export cleaned Excel.
10. Persist immutable audit entries for all critical actions.

---

## 4) Functional Requirements

## 4.1 Upload and Parsing
- Accept `.xlsx`, `.csv`, `.pdf`.
- Support multi-file bulk upload per case.
- Verify MIME and magic bytes (not extension-only checks).
- Store SHA-256 hash of every file for evidence integrity.
- Parse digital PDFs via tabular extraction; scanned PDFs via OCR.
- Bank format detection with confidence score and parser version.

## 4.2 Data Normalization and Quality
Canonical fields:
- `txn_date`, `value_date`, `amount`, `direction`, `balance`, `narration`, `currency`, `counterparty_name`, `counterparty_account`, `account_no`, `bank_code`, `channel`, `reference`, `branch`, `raw_row_id`.

Quality controls:
- Date normalization (`YYYY-MM-DD`, Africa/Lagos timezone).
- Debit/credit conversion into signed amount convention.
- Deterministic dedup key hash.
- Parse-confidence threshold to route low-confidence rows to manual correction queue.

## 4.3 Analytics and Detection
Required starter rules:
1. High-value cash deposit.
2. Structuring near threshold.
3. Rapid pass-through (inflow then quick outflow).
4. Round-tripping indicators.
5. Layering via multi-hop transfer chains.
6. Counterparty concentration.
7. Dormant-account activity surge.

Optional ML features:
- Account anomaly score.
- Transaction clustering.
- Risk score per account and per counterparty.

## 4.4 Investigator Workspace
- Global search across narration/reference/counterparty/account number.
- Filters for date, amount, direction, channel, risk score, and parser confidence.
- Saved views and reusable filter presets.
- Timeline event pinning + evidence notes.
- Alert triage states: `open`, `under_review`, `dismissed`, `confirmed`.

## 4.5 Reporting and Export
- One-click case report (PDF/Word):
  - case summary,
  - suspicious findings,
  - methodology and trigger rationale,
  - charts and appendices,
  - evidence hashes.
- Export normalized transactions to Excel/CSV.
- Include report hash and generation metadata.

---

## 5) Non-Functional Requirements
- Availability target: 99.5% (MVP), 99.9% (post-MVP).
- Parse latency target: < 2 minutes for 5,000 transaction rows/file.
- Query response: < 2 seconds for common filtered views.
- Full auditability for all privileged or data-disclosure actions.
- Disaster recovery: encrypted backups + tested restore playbooks.

---

## 6) Security and Compliance Design

Authentication and session security:
- MFA for all users.
- SSO/IdP integration where available.
- Short-lived access tokens + rotation + secure cookie strategy.

Encryption:
- TLS 1.2+ in transit.
- AES-256 at rest (DB, object storage, backups).
- Envelope encryption via managed KMS.

Audit and chain-of-custody:
- Immutable audit stream for login, upload, view, export, rule changes, report generation.
- Hash raw uploads and generated reports.
- Version parser configs and detection-rule sets.

Application hardening:
- Strict input validation and server-side file checks.
- Rate limiting, CSRF protections, secure headers, strict CORS.
- Secrets via vault/KMS, never in source or logs.

Nigeria data protection:
- NDPA/NDPR-aligned data minimization, purpose limitation, retention.
- Role-based access logging and periodic access recertification.
- Defined retention/deletion policy for closed investigations.

---

## 7) Reference Architecture

Frontend:
- React + TypeScript.
- Visualization layer: ECharts or Plotly.

Backend:
- FastAPI (or Django) for API.
- Worker queue (Celery/RQ) for extraction, OCR, and analytics.
- Dedicated parser microservice to isolate file-processing risk.

Data layer:
- PostgreSQL for normalized operational data.
- S3-compatible object storage for raw statements/artifacts.
- Redis for queues/cache.

Security/operations:
- KMS + centralized audit sink + SIEM forwarding.
- Private network segmentation between web/API/workers/DB/storage.

---

## 8) Data Model (Minimum)

### `cases`
- `id`, `case_number`, `title`, `status`, `created_by`, `created_at`, `updated_at`

### `case_assignments`
- `id`, `case_id`, `user_id`, `role_in_case`, `assigned_at`

### `accounts`
- `id`, `case_id`, `account_no`, `bank_name`, `account_name`, `currency`, `created_at`

### `uploads`
- `id`, `case_id`, `filename`, `mime_type`, `sha256`, `uploaded_by`, `uploaded_at`, `parse_status`, `parse_confidence`, `parser_version`, `object_path`

### `transactions`
- `id`, `upload_id`, `account_id`, `txn_date`, `value_date`, `amount`, `direction`, `balance`, `narration`, `counterparty_name`, `counterparty_account`, `reference`, `channel`, `dedup_hash`, `risk_score`, `is_flagged`, `raw_row_id`

### `alerts`
- `id`, `case_id`, `transaction_id`, `rule_code`, `severity`, `score`, `explanation`, `status`, `created_at`, `resolved_at`, `resolved_by`

### `notes`
- `id`, `case_id`, `transaction_id`, `author_id`, `note_text`, `created_at`

### `audit_logs`
- `id`, `actor_id`, `action`, `resource_type`, `resource_id`, `ip_address`, `user_agent`, `timestamp`, `success`, `metadata_json`

---

## 9) API Contract (MVP)

- `POST /api/v1/cases` — create case.
- `POST /api/v1/cases/{caseId}/uploads` — upload statement file(s).
- `GET /api/v1/cases/{caseId}/uploads/{uploadId}/status` — parse status.
- `GET /api/v1/cases/{caseId}/transactions` — paginated filtered transaction list.
- `POST /api/v1/cases/{caseId}/analysis/run` — execute rules/analytics.
- `GET /api/v1/cases/{caseId}/alerts` — list alerts by severity/status.
- `POST /api/v1/cases/{caseId}/alerts/{alertId}/resolve` — resolve alert.
- `POST /api/v1/cases/{caseId}/reports/generate` — generate PDF/Word report.
- `GET /api/v1/cases/{caseId}/exports/transactions.xlsx` — export cleaned transactions.
- `GET /api/v1/audit/logs` — authorized audit/compliance view.

---

## 10) Parser Strategy for Multiple Banks
- Use adapter plugins: one adapter per bank format.
- Each adapter defines:
  - header signature patterns,
  - column mapping,
  - amount-direction normalization,
  - parser confidence logic.
- Unknown format fallback:
  - heuristic parser,
  - low-confidence quarantine queue,
  - analyst-assisted mapping UI.

---

## 11) Detection Rules — Parameter Examples
- `CASH_HIGH_VALUE`: threshold `>= 5,000,000 NGN` (configurable).
- `STRUCTURING_PATTERN`: >= 3 deposits in 7 days each within 90–99% of threshold.
- `RAPID_PASS_THROUGH`: outflow >= 80% of inflow within 48 hours.
- `COUNTERPARTY_CONCENTRATION`: single counterparty > 40% of monthly flow.

Each rule result should persist:
- trigger parameters at runtime,
- transaction IDs involved,
- confidence/score,
- human-readable rationale.

---

## 12) Dashboard and Visualization Scope
- Case overview KPIs: inflow/outflow/net/flagged transactions.
- Monthly cash flow chart.
- Suspicious activity timeline.
- Counterparty network graph.
- Transaction heatmap by weekday/hour.
- Alert severity distribution and resolution trend.

---

## 13) Delivery Plan

### Phase 1 (6–8 weeks)
- Auth (RBAC), case management, secure upload, Excel/CSV parser, normalized table, basic search/filter.

### Phase 2 (6–8 weeks)
- PDF + OCR pipeline, dedup, rule engine, dashboard v1, report generation.

### Phase 3 (4–6 weeks)
- Counterparty network analytics, anomaly model, risk scoring, collaborative annotations.

### Phase 4 (ongoing)
- Hardening: pen-test remediation, SIEM tuning, observability, legal/compliance refinements.

---

## 14) MVP Acceptance Criteria
- Investigators can upload and parse at least Excel/CSV and one major-bank PDF format.
- At least five suspicious rules execute and produce explainable alerts.
- Investigators can filter/search transactions and annotate findings.
- System generates downloadable PDF report with evidence hashes.
- Audit logs capture all privileged and export/report actions.

---

## 15) Implementation Notes
- Prioritize explainability over black-box scoring in early phases.
- Keep parser/rule versions immutable and traceable.
- Add human-in-the-loop correction for parser uncertainty.
- Separate PII-heavy fields from analytics views when feasible.

This blueprint is intended to be directly convertible into backlog tickets, API specs, data schemas, and security controls for implementation.
