# Architecture

## Pipeline shape: Extract → Transform → Derive → Load

```
┌───────────┐     ┌─────────────┐     ┌───────────┐     ┌───────────┐
│  Extract  │ ──▶ │  Transform  │ ──▶ │  Derive   │ ──▶ │   Load    │
│ (read)    │     │ (clean)     │     │ (compute) │     │ (write)   │
└───────────┘     └─────────────┘     └───────────┘     └───────────┘
      │                  │                   │                 │
      ▼                  ▼                   ▼                 ▼
 ZenGRC REST API    normalize shapes    new fields not     ZenGRC REST API
 GET /api/v2/<x>     flatten custom      native to ZenGRC   PUT custom
                      attributes         (scores, flags,    attribute(s)
                                          rollups, staleness back onto the
                                          indicators, etc.)  same record
```

### 1. Extract (`src/zengrc_toolkit/extract.py`)

Pulls raw records for a given entity type out of ZenGRC via `GET /api/v2/<entity>`,
handling pagination. Output: a list/iterator of raw JSON records, as close to the API's
native shape as possible. No business logic here — just reliable retrieval.

### 2. Transform (`src/zengrc_toolkit/transform.py`)

Takes raw records and normalizes them into a shape that's easier to work with downstream:

- Flattening nested/custom attributes into a predictable flat structure.
- Coercing types (dates, numbers) consistently.
- Filling in/marking missing values rather than silently dropping them.

This step should be **non-lossy and non-opinionated** — it reshapes data, it doesn't
decide what the data means.

### 3. Derive (`src/zengrc_toolkit/derive.py`)

This is where new value actually gets created — computing fields that don't exist
natively in ZenGRC. Examples of the *kind* of thing this might do (not prescriptive —
real logic needs a product/compliance conversation with the user first):

- A normalized 0–100 risk score from ZenGRC's raw `risk_score_values`.
- A "staleness" flag based on how long it's been since a record was last updated.
- Rollups — e.g. a Program-level derived score aggregated from its mapped Risks.

This module is intentionally left as stubs/TODOs in the initial scaffold. See
`CLAUDE.md` §5.

### 4. Load (`src/zengrc_toolkit/load.py`)

Writes derived values back into ZenGRC, most likely as custom attribute values on the
same record they were computed from, via `PUT /api/v2/<entity>/<id>`. Before writing,
this step should confirm the target custom attribute exists for that object type using
`GET /api/v2/<object_type>/custom_attributes` (see `docs/api/zengrc-api-overview.md`) —
don't assume an attribute ID; look it up.

## Orchestration

`src/zengrc_toolkit/pipeline.py` is the entry point that wires the four stages together
for a given entity type, with a `--dry-run` flag that runs Extract → Transform → Derive
and prints what *would* be written, without calling Load. Always default to dry-run;
writing back to a live GRC system should be an explicit, deliberate action.

## Phase 3: Chrome extension

`extensions/chrome-extension/` is scaffolded but empty. The eventual idea is a Manifest
V3 extension that runs alongside the ZenGRC web UI and can trigger the same
extract/transform/derive/load logic in-browser (e.g. "compute and show the derived risk
score for the Risk I'm currently viewing"). Since a Chrome extension can't run Python
directly, this will most likely need the Python toolkit to run as a small local or
hosted service that the extension calls into — that design decision is deferred until
Phase 1–2 are solid.
