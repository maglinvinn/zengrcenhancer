"""Extract: pull raw records out of ZenGRC.

Deliberately does no reshaping or business logic — that's transform.py and derive.py's
job. This module's only responsibility is reliable retrieval.

TODO (Phase 2): the real pagination shape (page/limit params? cursor-based? an envelope
with a total count?) isn't confirmed yet — see docs/api/zengrc-api-overview.md, "Open
questions for Phase 2". `iter_entity` below assumes a simple `limit`/`offset` pattern as
a placeholder; confirm and adjust once the real OpenAPI spec is available.
"""

from __future__ import annotations

from typing import Any, Iterator

from .client import ZenGRCClient

DEFAULT_PAGE_SIZE = 100


def iter_entity(
    client: ZenGRCClient, entity_type: str, page_size: int = DEFAULT_PAGE_SIZE
) -> Iterator[dict]:
    """Yield every record of `entity_type` (e.g. "risks", "programs"), paginating as needed.

    PLACEHOLDER pagination logic — confirm the real shape against the live API/spec
    before relying on this for anything beyond a handful of records.
    """
    offset = 0
    while True:
        page = client.get(entity_type, params={"limit": page_size, "offset": offset})
        records = _records_from_page(page)
        if not records:
            return
        yield from records
        if len(records) < page_size:
            return
        offset += page_size


def _records_from_page(page: Any) -> list[dict]:
    """Normalize whatever shape a list response comes back as into a plain list.

    Handles both "bare list" and "enveloped" (e.g. {"data": [...]}) response shapes as a
    defensive placeholder, since the real envelope shape isn't confirmed yet.
    """
    if isinstance(page, list):
        return page
    if isinstance(page, dict):
        for key in ("data", "results", "items"):
            if key in page and isinstance(page[key], list):
                return page[key]
    return []


def fetch_custom_attribute_definitions(client: ZenGRCClient, entity_type: str) -> list[dict]:
    """Fetch the org-defined custom attribute schema for a given entity type.

    See docs/api/zengrc-api-overview.md, "Custom attributes" — these are dynamic per org
    and must be discovered at runtime rather than hardcoded.
    """
    result = client.get(f"{entity_type}/custom_attributes")
    return _records_from_page(result) or (result if isinstance(result, list) else [])
