import pytest

from zengrc_toolkit.config import ZenGRCConfig


@pytest.fixture
def fake_config() -> ZenGRCConfig:
    return ZenGRCConfig(
        tenant="testtenant",
        region="us",
        key_id="test_key_id",
        key_secret="test_key_secret",
    )
