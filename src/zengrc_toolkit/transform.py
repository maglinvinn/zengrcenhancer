"""Transform: reshape raw ZenGRC records into something easier to work with.

This step should be non-lossy and non-opinionated — it reshapes data, it doesn't decide
what the data means (that's derive.py). Typical responsibilities:

- Flattening nested/custom attributes into a predictable flat structure.
- Coercing types (dates, numbers) consistently.
- Marking missing values explicitly rather than silently dropping them.
"""

from __future__ import annotations

from typing import Any


def normalize_record(record: dict) -> dict:
    """Flatten a single raw ZenGRC record into a predictable, flat-ish shape.

    Nested `custom_attributes` (if present) are hoisted into the top level with a
    `custom__` prefix so downstream code doesn't need to know ZenGRC's nesting shape.
    Everything else is passed through unchanged.

    This is a reasonable starting shape, not a finished spec — adjust once real records
    have been inspected.
    """
    flat: dict[str, Any] = {}
    custom_attributes = record.get("custom_attributes") or {}

    for key, value in record.items():
        if key == "custom_attributes":
            continue
        flat[key] = value

    if isinstance(custom_attributes, dict):
        for attr_key, attr_value in custom_attributes.items():
            flat[f"custom__{attr_key}"] = attr_value
    elif isinstance(custom_attributes, list):
        # Some ZenGRC responses may represent custom attributes as a list of
        # {"id"/"name": ..., "value": ...} objects rather than a dict — handle both
        # until the real shape is confirmed.
        for item in custom_attributes:
            if isinstance(item, dict) and "name" in item:
                flat[f"custom__{item['name']}"] = item.get("value")

    return flat


def normalize_records(records: list[dict]) -> list[dict]:
    return [normalize_record(r) for r in records]
