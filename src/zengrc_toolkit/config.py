"""Configuration loading for zengrc_toolkit.

Credentials and tenant info are read from environment variables (typically populated via
a local `.env` file — see docs/setup.md) rather than hardcoded, so this toolkit stays
reusable across tenants/environments and credentials never end up in source control.

NOTE: the `<tenant>.api.zengrc.com` / `<tenant>.api-eu.zengrc.com` host pattern used here
is an inferred convention, not an officially confirmed one. Verify it against your own
tenant before relying on it. See docs/api/zengrc-api-overview.md.
"""

from __future__ import annotations

import os
from dataclasses import dataclass

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:  # pragma: no cover - python-dotenv is a soft dependency
    pass


class ConfigError(RuntimeError):
    """Raised when required configuration is missing or invalid."""


@dataclass(frozen=True)
class ZenGRCConfig:
    tenant: str
    region: str  # "us" or "eu"
    key_id: str
    key_secret: str

    @property
    def base_url(self) -> str:
        suffix = "-eu" if self.region.lower() == "eu" else ""
        return f"https://{self.tenant}.api{suffix}.zengrc.com"

    @classmethod
    def from_env(cls) -> "ZenGRCConfig":
        tenant = os.environ.get("ZENGRC_TENANT")
        region = os.environ.get("ZENGRC_REGION", "us")
        key_id = os.environ.get("ZENGRC_KEY_ID")
        key_secret = os.environ.get("ZENGRC_KEY_SECRET")

        missing = [
            name
            for name, value in [
                ("ZENGRC_TENANT", tenant),
                ("ZENGRC_KEY_ID", key_id),
                ("ZENGRC_KEY_SECRET", key_secret),
            ]
            if not value
        ]
        if missing:
            raise ConfigError(
                "Missing required environment variable(s): "
                + ", ".join(missing)
                + ". Copy examples/.env.example to .env and fill it in "
                "(see docs/setup.md)."
            )

        if region.lower() not in ("us", "eu"):
            raise ConfigError(f"ZENGRC_REGION must be 'us' or 'eu', got: {region!r}")

        return cls(tenant=tenant, region=region, key_id=key_id, key_secret=key_secret)
