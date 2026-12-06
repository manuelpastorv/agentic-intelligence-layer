# Start your own Intelligence Layer

## 1. Initialize

In a clone of the starter:

```sh
python3 -m ail init --workspace workspaces/my-project
```

If the path is not empty, choose another path. Edit its `north-star.md`: purpose, scope, decisions, exclusions, evidence requirements and approving owner. Local workspaces have a conservative ignore file and the starter ignores the default `workspace/` and `workspaces/` locations. Private data must never be pushed to the public starter. Before using an agent/provider check your organization's permission, provider handling and retention settings.

## 2. Import sources and discover candidates

Copy authorized UTF-8 `.txt` and `.md` records into `workspaces/my-project/sources/`. Preserve originals separately and keep page/section mapping when converting PDFs/scanned images. Use immutable source revisions (e.g. report-2026-06.md and report-2026-07.md). The starter rejects unsupported formats instead of pretending to ingest them.

```sh
python3 -m ail catalog --workspace workspaces/my-project
python3 -m ail ingest --workspace workspaces/my-project
python3 -m ail query "operating turbines" --workspace workspaces/my-project
```

Before claims are curated, unscoped queries provide candidate passages with exact source lines and hashes. Raw passages are unreviewed, not accepted facts. Scoped/dated queries intentionally do not include raw passages that lack curated scope/date metadata.

## 3. Review and promote a claim

Example: a fictional `plant.txt` contains on line 1: `Observed operating turbines: 5 units.` Ask the agent to propose the following record, replace the checksum using the real catalog, and save as a local private `candidate.json`. Review the original yourself before promotion.

```json
{
  "id": "E-001",
  "scope": "Plant-A",
  "key": "operating_turbines",
  "value": 5,
  "unit": "units",
  "observed": "2026-06-30",
  "kind": "observation",
  "source": "plant.txt",
  "source_sha256": "REPLACE_WITH_ACTUAL_SHA256",
  "line_start": 1,
  "line_end": 1,
  "quote": "Observed operating turbines: 5 units.",
  "aliases": ["operating turbines", "turbinas operativas"],
  "supersedes": []
}
```

An observation date must come from evidence; use null if unknown (the example assumes the owner has a separately documented observation date). `observation` means the source records the specified value, including an observed plan/approval when the claim key describes that plan. `statement` is an attributed assertion; `inference` is a derived interpretation, not a verified fact. Do not convert a stated claim into an observation of delivery. A source can be false even if quoted correctly.

```sh
python3 -m ail record workspaces/my-project/candidate.json --reviewed --workspace workspaces/my-project
python3 -m ail ingest --workspace workspaces/my-project
python3 -m ail query "turbinas operativas" --scope Plant-A --workspace workspaces/my-project
```

The human review flag is an affirmation, not authentication. The executable validates exact fields, types, unique IDs, valid dates, source revision, locators and quotes. Numeric literals must appear in the quote, but their presence does NOT prove correct units, meaning or contextual entailment. The value field is a string or number; unit is explicit. Use canonical keys and consistent scope case. Aliases enable simple cross-language matching. Explicit supersession references old IDs in the same scope/key/unit, and requires a strictly later observation. Statements/inferences cannot retire an observation. A new revision must be justified by evidence. Rejected promotions do not change the register.

## 4. Work and maintain

- `status` compares current inputs to the persisted snapshot; `query` and `brief` rebuild from originals on every call in this minimal reference.
- `evidence`: active curated observation(s), structurally linked; not semantic verification.
- `qualified`: active assertions/inferences or some undated information.
- `conflict`: differing active values; reconcile before relying on a number.
- `clarify`: several equally matched keys/scopes; refine question/scope.
- `review`: unreviewed passages or undated claims; no active dated observation.
- `gap`: no matching eligible evidence, not a conclusion that the event/quantity is absent.

For an analytical task, provide both compatible comparison keys where necessary, choose an output path inside the private workspace's `deliverables/`, verify and render. Preserve earlier outputs; choose a fresh filename. The reference performs arithmetic and produces an internal candidate; professional narrative and approval require additional review. In general, a budget-to-date comparison is not necessarily a schedule-adjusted performance comparison.

Use a private `decisions/` record for confirmed actions, owners and review. Unknown owner or authorization remains unknown. Keep old sources, append reviewed superseding claims, and capture corrections in tests. If a previously pinned file is altered, the layer blocks queries until the correct version is restored or a reviewer explicitly repairs its register. Prefer archiving revisions rather than editing old versions; keep backups. Single-writer local use only; this is not a hardened multi-user platform.
