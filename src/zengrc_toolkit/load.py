"""Load: write derived values back into ZenGRC.

The expected pattern is: derived values get written back as custom attributes on the
record they were computed from. Before writing, callers should confirm the target custom
attribute actually exists for that object type (see
extract.fetch_custom_attribute_definitions) rather than assuming an attribute name/ID —
custom attributes are defined per-org and aren't fixed in the schema.

Writing to a live GRC system is a meaningful action — the pipeline (pipeline.py) should
always default to --dry-run and require an explicit flag to actually call functions in
this module.
"""

from __future__ import annotations

from typing import Any

from .client import ZenGRCClient


def update_custom_attributes(
    client: ZenGRCClient, entity_type: str, entity_id: str | int, values: dict[str, Any]
) -> Any:
    """Write derived values back onto a record's custom attributes.

    `values` should already be keyed by the *actual* custom attribute name/id as it
    exists in ZenGRC (confirm via extract.fetch_custom_attribute_definitions first) —
    not the `custom__`-prefixed keys used internally by transform.py/derive.py. Mapping
    from internal derived-field names to real ZenGRC custom attribute identifiers is a
    Phase 2 task once the real custom attribute schema is known.
    """
    payload = {"custom_attributes": values}
    return client.put(f"{entity_type}/{entity_id}", json_body=payload)
