# Contributing

This is currently a small internal toolkit, so these guidelines are intentionally light.

## Before you start

Read `CLAUDE.md` first — it has the full project context, what's confirmed vs. assumed
about the ZenGRC API, and the current priority order for Phase 2 work.

## Local setup

See `docs/setup.md`. tl;dr:

```powershell
.\scripts\setup.ps1
```

## Workflow

1. Create a branch off `main`.
2. Make your change. If you're changing `src/zengrc_toolkit/`, add/update tests in
   `tests/` — everything there should run against mocked HTTP, never the live API.
3. Run the checks locally before opening a PR:
   ```powershell
   pytest
   ruff check src tests
   ```
4. Open a PR. CI (`.github/workflows/ci.yml`) runs the same checks.

## Conventions

- Credentials never get committed. `.env` is git-ignored; only `examples/.env.example`
  (with blank values) is tracked.
- Anything that writes to the live ZenGRC API should be opt-in and explicit (see how
  `pipeline.py` defaults to `--dry-run`) — never make a write path the default behavior.
- If you confirm or correct something in `docs/api/zengrc-api-overview.md` (e.g. the real
  pagination shape, the real tenant→API-host pattern), update that file **and** remove
  the corresponding caveat from `CLAUDE.md` §4 so the "confirmed vs. assumed" table stays
  accurate.
