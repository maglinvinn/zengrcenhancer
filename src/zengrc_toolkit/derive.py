"""Derive: compute new values that don't exist natively in ZenGRC.

This is intentionally left mostly as a stub. What's worth deriving (a normalized risk
score? a staleness flag? a Program-level rollup of its mapped Risks?) is a product /
compliance decision, not an engineering one — that conversation needs to happen with the
user before real logic goes here. See CLAUDE.md, section 5 and 6.

Everything below is illustrative scaffolding to show the intended shape, not a real
implementation. Replace `example_staleness_flag` (or remove it) once real requirements
are known.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any


def derive_fields(record: dict) -> dict[str, Any]:
    """Compute derived fields for a single normalized record.

    Returns a dict of {field_name: value} to be written back to ZenGRC (typically as
    custom attributes) by load.py. Returns an empty dict by default — this is a
    placeholder pipeline stage, not real business logic.
    """
    derived: dict[str, Any] = {}
    derived.update(_example_staleness_flag(record))
    return derived


def _example_staleness_flag(record: dict, stale_after_days: int = 90) -> dict[str, Any]:
    """EXAMPLE derived value — illustrates the pattern, not a real requirement.

    Flags a record as "stale" if its `updated_at` field (if present) is older than
    `stale_after_days`. Field name and threshold are guesses; confirm against real
    ZenGRC field names before using this for anything.
    """
    updated_at_raw = record.get("updated_at")
    if not updated_at_raw:
        return {}

    try:
        updated_at = datetime.fromisoformat(str(updated_at_raw).replace("Z", "+00:00"))
    except ValueError:
        return {}

    age_days = (datetime.now(timezone.utc) - updated_at).days
    return {"derived__is_stale": age_days > stale_after_days, "derived__age_days": age_days}
