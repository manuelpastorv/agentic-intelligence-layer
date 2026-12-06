# Organization-wide Intelligence Layer

## The product

One private organizational corpus, multiple departments, many agents. The organization owns its indexed files, original revisions and structured facts. An agent receives bounded source evidence instead of re-reading thousands of documents into its context. Your existing engagement workspace (`python -m ail`) is still available for the original narrow analytical workflow; `python -m ail org` is the scalable corpus mode.

```mermaid
flowchart LR
   S[Authorized source folders] --> I[Incremental ingestion and quarantine]
   I --> O[(Original versions and metadata)]
   I --> F[(SQLite FTS5 unified corpus)]
   O --> E[Reviewable claims]
   P[Current area and document policy] --> Q[Authorized query interface]
   F --> Q
   E --> Q
   Q --> A[Codex / Claude / other agent]
   O --> V[Re-extract citation verifier]
   A --> V
   A --> R[Human-reviewed analysis and decisions]
   R --> E
```

## 1. Try real scale, without your company data

Python 3.10+ with SQLite FTS5. No API key. Run in the clone:

```sh
python3 -m ail org demo --documents 2400 --workspace workspaces/demo-company
python3 -m ail org sync --workspace workspaces/demo-company
python3 -m ail org query "ORION-043" --workspace workspaces/demo-company --principal analyst --area finance --area delivery --area procurement
python3 -m ail org catalog --workspace workspaces/demo-company --principal analyst --entity ORION-043
```

The fictitious organization has finance, delivery, procurement, sales, legal and people departments, with 400 generated documents each. Analyst can access the first five (with an additional restriction on one finance file); HR can access people; director has all configured groups. This simulates policies; it does not authenticate people.

```sh
python3 -m ail org query "HR-SECRET-007" --workspace workspaces/demo-company --principal analyst --area people
python3 -m ail org query "HR-SECRET-007" --workspace workspaces/demo-company --principal hr --area people --limit 2
```

Run a repeatable destructive test only in an **empty generated fixture workspace**; the benchmark updates and removes fictional files as part of testing, never an existing company workspace:

```sh
python3 -m ail org benchmark --documents 2400 --workspace workspaces/benchmark-2400
python3 -m ail org benchmark --documents 12000 --workspace workspaces/benchmark-12000
```

## 2. Create your own private organization

```sh
python3 -m ail org init --workspace workspaces/my-company
```

Edit `workspaces/my-company/north-star.md` and `organization.json` before importing files. Set explicit areas and local principals. Defaults are one "general" area and "owner" with "staff" group.

Example policy:

```json
{
  "areas": {
    "finance": ["staff"],
    "delivery": ["staff"],
    "people": ["hr"]
  },
  "principals": {
    "analyst": ["staff"],
    "hr": ["hr"],
    "director": ["staff", "hr", "restricted"]
  },
  "document_permissions": {
    "finance/payroll-budget.xlsx": ["restricted"]
  },
  "aliases": {
    "presupuesto": ["budget", "forecast"],
    "proveedores": ["supplier", "vendor"]
  }
}
```

An allowed principal must match at least one area group AND, when configured, at least one document-specific group. Unknown areas are quarantined; unknown principals cannot query. Empty group lists deny access. Apply appropriate policies at the start, including to sensitive material contained in multi-purpose documents. No automatic ACL discovery from source systems.

Place authorized originals into `inbox/<area>/`. Copy from a local export/synced directory; preserve the area path and original filename to maintain document identity. Avoid copying source data into tracked files. The local workspace root and default `workspaces/` are git-ignored, not security boundaries.

Optional explicit metadata `metadata.json` maps paths relative to inbox, not absolute paths. It enables exact entity/catalog filters and observational cutoffs. Raw retrieval works without metadata; unknown dates remain unknown.

```json
{
  "finance/orion-june.pdf": {
    "title": "Orion June financial report",
    "observed": "2026-06-30",
    "kind": "observation",
    "entities": ["ORION-043"],
    "tags": ["budget", "delivery"]
  }
}
```

Allowed kinds: document, observation, statement, plan, decision, inference, unknown. These are supplied by the operator, not inferred truth. Document/path changes create new versions; path rename is withdrawal plus new identity. Use stable paths for revisions. Never intentionally overwrite an original before it has been synced if its history must be preserved.

## 3. Ingest and maintain cumulative knowledge

```sh
python3 -m ail org sync --workspace workspaces/my-company
python3 -m ail org status --workspace workspaces/my-company --principal analyst
# Optional foreground polling; stop with Ctrl-C
python3 -m ail org watch --interval 60 --workspace workspaces/my-company
```

Sync hashes source bytes and metadata, parses only new/revised records, commits the snapshot transactionally, reports unchanged and quarantined entries, and archives original bytes by content hash. It retains historical versions, but withdrawals stop being queryable through the interface. Policy changes are applied immediately at each read; inbox content changes become visible on a successful sync. Last-sync timestamps are explicit. File system scans still read/hashes all originals on each sync, so large byte volumes may require event-driven connector extensions. Local writes are single-operator; keep a backed-up workspace.

Supported extractors:

| Format | Locator | Requirement/limit |
|---|---|---|
| UTF-8 MD, TXT, CSV, JSON, JSONL | Original text line ranges | Raw text only; CSV multiline logical records and JSON semantics are not inferred. |
| DOCX | Extracted paragraph ranges | Standard-library Office XML; no layout fidelity guarantee. |
| PPTX | Slide XML number and extracted text range | Standard-library Office XML; no slide-order/graphic/OCR fidelity guarantee. |
| PDF | Page and extracted-text line range | Install trusted local `pdftotext`; scans without text quarantined. |
| XLSX | Worksheet and row range | Optional `openpyxl` (`python3 -m pip install openpyxl`); formulas represented, not evaluated. |

Reference limits: 25 MB per original, 3 million extracted characters, bounded Office XML/workbook dimensions, 1,000 slides. Unsupported files, corrupt files, empty extracted text, unknown areas and missing optional extractors are quarantined. No OCR, legacy Office formats, emails/attachments or native SaaS connectors. Sandbox/harden parsers for untrusted files in production.

## 4. Ask the entire organization

```sh
python3 -m ail org query "What do finance and delivery say about Orion?" --workspace workspaces/my-company --principal analyst --area finance --area delivery --entity ORION-043
python3 -m ail org catalog --workspace workspaces/my-company --principal analyst --entity ORION-043 --limit 50
python3 -m ail org document "finance/orion-june.pdf" --workspace workspaces/my-company --principal analyst --limit 12
python3 -m ail org history "finance/orion-june.pdf" --workspace workspaces/my-company --principal analyst
```

Search uses persistent FTS5 ranking, explicit aliases and optional exact entity filters. Request multiple departments when comparing them; the query interleaves results so one department does not dominate the packet. Results contain path, area, revision and original hash, source quote and locator, metadata, passage ID and observed date. Use `catalog` for authorized record counts and paginated enumeration, and `document` for deeper reading (pass `--offset` and `--version-id` for historical access).

`candidates` means unreviewed passages, not direct answers. `partial` means one or more requested areas did not produce evidence in the bounded packet; unavailable and forbidden material are not distinguished. `gap` does not mean the event is absent. Exact entity metadata filters exclude records without that metadata. For broad or semantic questions, ask the agent to decompose the question, search multiple aliases/entities/areas, inspect originals and explicitly report coverage gaps. Lexical matching alone is not semantic entailment, completeness or a universal natural-language oracle.

`--observed-before` filters active document revisions by supplied observation metadata; it is not a time-travel reconstruction of organizational knowledge. Unknown dates are excluded by that filter.

Save and verify a packet:

```sh
python3 -m ail org query "ORION-043" --workspace workspaces/demo-company --principal analyst --area finance > workspaces/demo-company/packet.json
python3 -m ail org verify workspaces/demo-company/packet.json --workspace workspaces/demo-company --principal analyst
```

Verification re-extracts cited quotes from hash-checked archived originals, checks the same source locator and current access, and labels historical revisions. It never verifies the truth of the source or model interpretation.

## 5. Promote important facts instead of curating thousands of documents

Ask the agent to propose a claim from a query packet. After a human reviews the original, scope, date, units and authority, save the following JSON with the complete unchanged citation object included in place of the placeholder:

```json
{
  "id": "C-ORION-01",
  "entity": "ORION-043",
  "metric": "budget",
  "scope": "program",
  "value": 672,
  "unit": "credits",
  "kind": "observation",
  "observed": "2026-08-15",
  "citation": {},
  "supersedes": []
}
```

The number is illustrative; copy the exact supported value from your source. `citation` is one complete hit from `org query` or `org document` (never fabricate it). Stored claims refer to current source revisions at promotion; numeric literals must appear in the citation; source integrity is verified, not semantic truth. Promote only high-value claims after review, not every document.

```sh
python3 -m ail org record-claim workspaces/my-company/claim.json --reviewed --workspace workspaces/my-company --principal analyst
python3 -m ail org claims --entity ORION-043 --metric budget --scope program --workspace workspaces/my-company --principal analyst
```

Claims use the same uncertainty states as engagement mode; differing accessible current observations are conflicts, undated claims are review items, revisions of a source retire its prior curated facts pending re-review. Explicit supersession is allowed only for a later observation of the same entity/metric/scope/unit, never by a weaker statement. History is relative to the sources visible to the principal; restricted or withdrawn documents are not disclosed. The flag is a local assertion of human review, not authentication. Store material decisions separately, with owner and approval; no claim or agent output authorizes action.

## 6. Agent integration

Run the read-only organization MCP server with a fixed configured principal:

```sh
python3 -m ail.org_mcp --workspace /absolute/path/to/private-company --principal analyst
```

Use the pattern in [MCP configuration](MCP.md), substituting module `ail.org_mcp` and adding `--principal`, `analyst`. Tools: org_query, org_catalog, org_document, org_history, org_claims, org_verify, org_status. The caller cannot change principal through tool parameters; the operator configuring the process can. No authenticated user/tenant separation exists; a trusted local operator can directly access the database, archive, source files and policy, or start another principal. Do not expose this server to untrusted users as an enterprise authorization boundary. A connected model sees returned data; use only authorized clients/providers.

Agent prompt:

> Build and maintain the organizational Intelligence Layer. Use one authorized corpus across all configured areas. Check the last sync, search across relevant departments and exact entities, inspect cited originals if needed, prefer reviewed claims for high-value metrics, show conflicts and missing evidence, and prepare an evidence-bound work product without assuming authority. Do not copy private content into tracked files or send it to unapproved providers.

## 7. What makes it a reference, not a deployed enterprise system

The public starter provides source accumulation, retrieval, evidence, revision history, explicit policy filtering and claims. A true enterprise implementation needs native connectors and source-ACL sync, authentication, identity binding, encryption, tenant isolation, secure data deletion/retention, observability, backup/recovery, automatic evidence review, hybrid semantic retrieval and independent quality evaluation. See [contract](../ORG_CONTRACT.md) and [scale evidence](../evaluations/ORGANIZATION_RECEIPT.md). Do not present synthetic results as model-level superiority.
