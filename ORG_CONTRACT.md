# AIL-002 — Organizational Intelligence release contract

## North Star

A single, continuously maintained corpus makes the authorized knowledge of an enterprise queryable across departments, entities and document revisions. It must begin serving evidence as soon as files are indexed, without requiring every document to be curated. Agents use the same model-independent interfaces to investigate, analyze and prepare work. The corpus is not a collection of isolated notebook silos.

The commercial promise is cumulative organizational intelligence, not a claim of superior model reasoning. This release is a local, trusted-operator reference, not a multi-tenant enterprise service.

| ID | Requirement | Acceptance gate |
|---|---|---|
| ORG-01 | One organization-wide corpus | Index at least 2,400 synthetic documents across six departments; retrieve all five authorized department records and their exact expected metric passages for each of ten cross-area entity queries (50/50). |
| ORG-02 | Incremental accumulation | Unchanged files require zero re-extraction; adding, revising and removing documents affects only changed records; preserve historical versions and source hashes. |
| ORG-03 | Heterogeneous sources | TXT/MD/CSV/JSON/JSONL/DOCX/PPTX; optional text PDF and XLSX extraction with locator evidence. Unsupported/unreadable files quarantined, never silently treated as indexed. |
| ORG-04 | Search and inventory | Persistent SQLite FTS5; bounded evidence packet, lexical aliases, per-area balancing, explicit entity filters, paginated catalog, authorized counts and document passage reads. No fixed notebook/source quota in the implementation. |
| ORG-05 | Provenance and time | Stable document path identity, revision ID, SHA-256, original archive, exact extraction locator, metadata observation date or unknown, last sync time, re-extractable source packets and history. |
| ORG-06 | Knowledge layer | Explicit reviewed promotion of source-pinned claims, numeric literal checks, conflict, attribution, supersession, observation cutoff, stale revisions and permission-filtered claim queries. |
| ORG-07 | Access-filtered interfaces | Explicit area and per-document allow lists, deny unknown areas/principals, current policy at every read, filtering before result limit; unauthorized queries, catalog, document history, claims and verification blocked. Fixed principal in MCP adapter. |
| ORG-08 | Adoption and continuity | One self-contained CLI, folder-based ingestion, repeatable sync/watch, read-only MCP, independent model; existing engagement CLI and tests remain intact. |
| ORG-09 | Scale and measured evidence | 35 synthetic scale cases at 2,400 and 12,000 documents; original 27 tests plus organizational unit/integration suite; read-only CI runs 2,400-document acceptance; record actual local timings, no model-time claims. |
| ORG-10 | Honest boundary | Clearly distinguish candidate evidence from verified facts, local access filtering from authenticated enterprise security, active snapshot from live sources, and synthetic retrieval tests from independent work-quality evaluation. |

## Explicit exclusions / next maturity gates

- Production identity and authorization: authenticated principal binding (SSO), tenant/OS isolation, source-system ACL reconciliation, encrypted storage, retention and verified deletion, audit logging, safe concurrent writers.
- Native connectors for SharePoint, Google Drive, email, ticketing and databases, including incremental source change events and access revocation. File-based imports and locally synced exports work today under explicit authorization; no credentials or native SaaS sync included.
- Hybrid semantic retrieval, broad paraphrase testing, multilingual entailment, OCR, document layout/table fidelity, domain ontology/entity resolution, independent analytical quality and real organizational outcome evaluation.
- No automatic extrinsic factual claims, autonomous external actions or authorized decisions. No model provider, API key or external service required for the local reference.
- No universal performance guarantee: corpus sizes and timings are measurements on generated text documents, not arbitrary multi-gigabyte collections.

**Definition of done:** pass scale and regression tests, demonstrate current and historical source queries and fact review, publish reproducible artifacts and code without real organizational or customer data. See [execution receipt](evaluations/ORGANIZATION_RECEIPT.md).
