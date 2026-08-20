import pytest

from zengrc_toolkit.config import ConfigError, ZenGRCConfig


def test_base_url_us_region(fake_config):
    assert fake_config.base_url == "https://testtenant.api.zengrc.com"


def test_base_url_eu_region():
    config = ZenGRCConfig(
        tenant="testtenant", region="eu", key_id="id", key_secret="secret"
    )
    assert config.base_url == "https://testtenant.api-eu.zengrc.com"


def test_from_env_missing_vars(monkeypatch):
    monkeypatch.delenv("ZENGRC_TENANT", raising=False)
    monkeypatch.delenv("ZENGRC_KEY_ID", raising=False)
    monkeypatch.delenv("ZENGRC_KEY_SECRET", raising=False)

    with pytest.raises(ConfigError):
        ZenGRCConfig.from_env()


def test_from_env_success(monkeypatch):
    monkeypatch.setenv("ZENGRC_TENANT", "spartannash")
    monkeypatch.setenv("ZENGRC_REGION", "us")
    monkeypatch.setenv("ZENGRC_KEY_ID", "abc")
    monkeypatch.setenv("ZENGRC_KEY_SECRET", "def")

    config = ZenGRCConfig.from_env()
    assert config.base_url == "https://spartannash.api.zengrc.com"
