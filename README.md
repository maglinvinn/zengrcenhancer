# zengrc-toolkit

A scaffold for building tools that **extract**, **clean**, **enrich**, and **write back**
data in a ZenGRC instance via its REST API — with a longer-term path toward in-browser
automation via a companion Chrome extension.

> **Status:** Foundational scaffold only. No pipeline logic is implemented yet — this repo
> exists to give an agentic coding session (e.g. Claude Code) a clean, well-documented
> starting point. See [`CLAUDE.md`](./CLAUDE.md) for full handoff context.

## What this is for

ZenGRC stores governance/risk/compliance data (Risks, Controls, Audits, Policies, Programs,
Vulnerabilities, People, etc.) behind a REST API. This toolkit is meant to:

1. **Extract** records for one or more entity types out of ZenGRC.
2. **Transform** ("massage") that data — normalize shapes, flatten custom attributes, clean
   up inconsistent values.
3. **Derive** new values — computed scores, rollups, flags — that don't exist natively in
   ZenGRC but are useful to the org.
4. **Load** those derived values back into ZenGRC (e.g. as custom attribute updates),
   turning ZenGRC into a slightly smarter version of itself.
5. *(Later phase)* Expose some of this as **in-browser automation** via a Chrome extension
   that works alongside the ZenGRC web UI.

## Project layout

```
zengrc-toolkit/
├── CLAUDE.md                  # Full handoff context for an agentic coding session
├── docs/
│   ├── api/                   # What we currently know about the ZenGRC REST API
│   ├── architecture.md        # Extract → Transform → Derive → Load pipeline design
│   └── setup.md               # How to get credentials and configure the toolkit
├── src/zengrc_toolkit/        # Core Python package (client, extract, transform, derive, load)
├── tests/                     # Unit tests (mocked HTTP — no live API calls)
├── scripts/                   # Setup + maintenance scripts (incl. PowerShell)
├── extensions/chrome-extension/  # Placeholder for the future browser automation layer
└── examples/                  # Example configs / sample usage
```

## Quickstart (once implemented)

```powershell
# 1. Clone / unzip this repo, then from the project root:
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"

# 2. Copy the example env file and fill in your credentials
copy examples\.env.example .env

# 3. Run the test suite (safe — no live API calls)
pytest

# 4. Run the pipeline (once implemented)
python -m zengrc_toolkit.pipeline --entity risks --dry-run
```

## Why Python (for now)

Python was picked as the default for the core extract/transform/derive/load package because
it's a strong fit for API-driven ETL work and is easy to run from PowerShell on Windows. This
is a default, not a mandate — see `CLAUDE.md` for the reasoning and how to change course.
The future Chrome extension will necessarily be JavaScript/TypeScript (Manifest V3), so this
project will end up polyglot by design.

## Documentation

- [`CLAUDE.md`](./CLAUDE.md) — full project context and handoff notes
- [`docs/api/zengrc-api-overview.md`](./docs/api/zengrc-api-overview.md) — what's known about the ZenGRC API
- [`docs/architecture.md`](./docs/architecture.md) — pipeline design
- [`docs/setup.md`](./docs/setup.md) — credentials & configuration
