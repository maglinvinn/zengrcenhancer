# ZenGRC Toolkit — Chrome Extension (Phase 3, not yet built)

This directory is a placeholder for a future Manifest V3 Chrome extension that would let
the extract/transform/derive logic in `src/zengrc_toolkit/` run alongside the live ZenGRC
web UI — e.g. showing a derived risk score inline on a Risk's page.

**Nothing here is implemented yet.** Per `CLAUDE.md`, this should only be started once
Phase 1 (this scaffold) and Phase 2 (a working end-to-end pipeline for at least one
entity) are solid.

## Known design constraint

A Chrome extension can't run Python directly. So this will most likely need the Python
toolkit to run behind a small local or hosted API that the extension calls into, rather
than porting the ETL logic to JavaScript. That's a Phase 3 design decision, not a Phase 1
one — don't build it yet, just keep the constraint in mind.

## `manifest.json`

A minimal Manifest V3 skeleton is included (`manifest.json`) so the folder structure is
in place, but it has no functional background/content scripts yet.
