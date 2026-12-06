# AIL-002 organizational acceptance receipt

**Date:** 2026-12-06. **Method:** local Python 3.12.16 / SQLite 3.53.1, no model/API service. Deterministic generated company corpus, six areas, varied text sections and repeated background noise. Fresh workspace for each scale test. Synchronization timings cover inventory, policy/metadata load, hashing, extraction and database commit, excluding fixture generation and receipt write. No real client documents.

| Gate | 2,400 documents | 12,000 documents |
|---|---:|---:|
| Indexed originals | 2,400 | 12,000 |
| Initial passages | 10,873 | 56,171 |
| Scale cases | 35/35 | 35/35 |
| Generated corpus bytes | 11,258,181 | 56,772,758 |
| Full initial sync (ms) | 685.51 | 2,702.12 |
| Unchanged sync (ms) | 171.85 | 849.23 |
| Incremental sync (ms) | 171.67 | 849.71 |
| Cross-area packet query median (ms, 10 samples) | 5.59 | 22.03 |
| Maximum query (ms, 10 samples) | 6.24 | 23.38 |

Reproducible results: [2,400](organization-scale-2400.json) and [12,000](organization-scale-12000.json).

Scale checks include complete across-area retrieval for ten entity IDs, ACL exclusion at area and document level, approved confidential retrieval, paginated entity inventory, document replay, bilingual alias, curated conflict across finance and delivery, revision invalidation, permission revocation without reindex, addition/revision/withdrawal, historical citation labeling, no re-extraction when unchanged, tamper rejection and explicit gap.

**Regression:** 46/46 tests passed locally, including the 27 previous engagement-mode tests. The PDF and XLSX optional-format tests ran locally with pdftotext and openpyxl present. The read-only CI workflow runs core tests and the 2,400-document synthetic benchmark; optional format tests skip if extractors are unavailable. The existing 12 engagement cases remain independent of these scale cases.

**Limitations:** This is generated text with strong known entity IDs, not an independent semantic benchmark, large real-world Office/PDF corpus, enterprise security audit, or a measurement of LLM answer time. Query measurements cover evidence retrieval only, not model reasoning; no automatic native cloud connectors or actual authenticated multi-user security are claimed. Timings are hardware and corpus dependent. The organizational API exposes access-filtered results, not security isolation against an operator who can read the local filesystem or SQLite index.

**Acceptance:** local scale, incremental corpus, source-bound facts and query path demonstrated. Independent model quality, native connector ACL synchronization and multi-user enterprise deployment remain separate gates.
