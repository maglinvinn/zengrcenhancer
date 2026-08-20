"""Pipeline: orchestrates Extract -> Transform -> Derive -> (optionally) Load.

Usage:
    python -m zengrc_toolkit.pipeline --entity risks --dry-run

Always defaults to --dry-run. Writing back to a live GRC system should be an explicit,
deliberate choice, not the default behavior of a script someone runs while exploring.
"""

from __future__ import annotations

import argparse
import json
import sys

from .client import ZenGRCClient
from .config import ConfigError, ZenGRCConfig
from .derive import derive_fields
from .extract import iter_entity
from .transform import normalize_record


def run(entity: str, dry_run: bool, limit: int | None = None) -> int:
    try:
        config = ZenGRCConfig.from_env()
    except ConfigError as exc:
        print(f"Configuration error: {exc}", file=sys.stderr)
        return 1

    client = ZenGRCClient(config)

    processed = 0
    for raw_record in iter_entity(client, entity):
        normalized = normalize_record(raw_record)
        derived = derive_fields(normalized)

        if dry_run:
            print(
                json.dumps(
                    {
                        "id": normalized.get("id"),
                        "would_write": derived,
                    },
                    default=str,
                )
            )
        else:
            # TODO (Phase 2): map `derived` field names to real ZenGRC custom attribute
            # identifiers (see load.py) before actually writing. Left unimplemented so
            # this scaffold can never accidentally write to a live instance.
            raise NotImplementedError(
                "Live writes are not implemented yet in this scaffold — see load.py "
                "and CLAUDE.md section 5. Run with --dry-run for now."
            )

        processed += 1
        if limit and processed >= limit:
            break

    print(f"Processed {processed} {entity} record(s).", file=sys.stderr)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the zengrc_toolkit ETL pipeline.")
    parser.add_argument("--entity", required=True, help="Entity type, e.g. 'risks'")
    parser.add_argument(
        "--dry-run",
        action="store_true",
        default=True,
        help="Print what would be written instead of writing it (default: on)",
    )
    parser.add_argument(
        "--limit", type=int, default=None, help="Stop after N records (useful while testing)"
    )
    args = parser.parse_args(argv)
    return run(entity=args.entity, dry_run=args.dry_run, limit=args.limit)


if __name__ == "__main__":
    raise SystemExit(main())
