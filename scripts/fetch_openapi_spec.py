#!/usr/bin/env python3
"""Best-effort downloader for ZenGRC's real OpenAPI/Swagger spec.

Why this exists: the scaffold in docs/api/zengrc-api-overview.md was compiled from
search-engine snippets, not the actual spec, because the environment that generated this
project had no live network access and couldn't execute the JavaScript that renders
https://docs.api.zengrc.com/. This script is meant to be run somewhere with real internet
access (i.e. your machine, not a sandboxed agent) to fetch the ground-truth spec instead.

It tries a handful of common locations for the underlying OpenAPI JSON/YAML document,
since the exact path isn't confirmed. If none of these work, open
https://docs.api.zengrc.com/ (or your tenant-specific mirror, e.g.
https://spartannash.api.zengrc.com/) in a browser, open dev tools -> Network tab, reload,
and look for a request to a .json/.yaml file — that's your real spec URL. Add it to
CANDIDATE_URLS below once you find it, or pass it directly with --url.

Usage:
    python scripts/fetch_openapi_spec.py
    python scripts/fetch_openapi_spec.py --url https://docs.api.zengrc.com/openapi.json
    python scripts/fetch_openapi_spec.py --tenant spartannash --region us
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import requests

OUTPUT_DIR = Path(__file__).resolve().parent.parent / "docs" / "api"

GENERIC_CANDIDATE_PATHS = [
    "openapi.json",
    "openapi.yaml",
    "swagger.json",
    "spec/openapi.json",
    ".redocly/openapi.json",
]


def candidate_urls(tenant: str | None, region: str) -> list[str]:
    bases = ["https://docs.api.zengrc.com"]
    if tenant:
        suffix = "-eu" if region.lower() == "eu" else ""
        bases.append(f"https://{tenant}.api{suffix}.zengrc.com")

    urls = []
    for base in bases:
        for path in GENERIC_CANDIDATE_PATHS:
            urls.append(f"{base}/{path}")
    return urls


def try_fetch(url: str) -> requests.Response | None:
    try:
        response = requests.get(url, timeout=15, headers={"Accept": "application/json,application/yaml,text/yaml"})
    except requests.RequestException as exc:
        print(f"  ✗ {url} — request failed: {exc}")
        return None

    if response.ok and response.content:
        content_type = response.headers.get("content-type", "")
        looks_like_html = "text/html" in content_type
        if not looks_like_html:
            print(f"  ✓ {url} — {response.status_code}, {len(response.content)} bytes")
            return response
        print(f"  ✗ {url} — {response.status_code} but looks like an HTML page, not a spec")
    else:
        print(f"  ✗ {url} — {response.status_code}")
    return None


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", help="A known-good spec URL — skips guessing entirely.")
    parser.add_argument("--tenant", default=None, help="Your ZenGRC tenant slug, e.g. spartannash")
    parser.add_argument("--region", default="us", choices=["us", "eu"])
    args = parser.parse_args()

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    urls_to_try = [args.url] if args.url else candidate_urls(args.tenant, args.region)

    print("Trying candidate OpenAPI spec URLs...")
    for url in urls_to_try:
        response = try_fetch(url)
        if response is not None:
            ext = "yaml" if "yaml" in url else "json"
            out_path = OUTPUT_DIR / f"openapi.{ext}"
            out_path.write_bytes(response.content)
            print(f"\nSaved spec to {out_path}")
            print("Next: regenerate docs/api/zengrc-api-overview.md from this file (it's currently notes-from-search-snippets, not ground truth).")
            return 0

    print(
        "\nNone of the guessed URLs worked. Open https://docs.api.zengrc.com/ (or your "
        "tenant's mirror) in a browser, check the Network tab for the real spec URL, and "
        "re-run this script with --url <that URL>."
    )
    return 1


if __name__ == "__main__":
    sys.exit(main())
