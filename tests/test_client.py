import base64
from unittest.mock import MagicMock

import pytest

from zengrc_toolkit.client import ZenGRCAPIError, ZenGRCClient


def _make_response(status_code=200, json_body=None, ok=True, reason="OK"):
    response = MagicMock()
    response.status_code = status_code
    response.ok = ok
    response.reason = reason
    response.content = b"{}" if json_body is not None else b""
    response.json.return_value = json_body
    return response


def test_authorization_header_is_correct_basic_auth(fake_config):
    session = MagicMock()
    session.headers = {}
    client = ZenGRCClient(fake_config, session=session)

    expected = base64.b64encode(b"test_key_id:test_key_secret").decode("ascii")
    assert session.headers["Authorization"] == f"Basic {expected}"


def test_get_returns_json_body(fake_config):
    session = MagicMock()
    session.headers = {}
    session.request.return_value = _make_response(json_body={"id": 1, "title": "Test"})
    client = ZenGRCClient(fake_config, session=session)

    result = client.get("programs/1")

    assert result == {"id": 1, "title": "Test"}
    session.request.assert_called_once()
    called_method, called_url = session.request.call_args[0]
    assert called_method == "GET"
    assert called_url == "https://testtenant.api.zengrc.com/api/v2/programs/1"


def test_non_ok_response_raises(fake_config):
    session = MagicMock()
    session.headers = {}
    session.request.return_value = _make_response(
        status_code=404, ok=False, reason="Not Found", json_body={"error": "not found"}
    )
    client = ZenGRCClient(fake_config, session=session)

    with pytest.raises(ZenGRCAPIError) as exc_info:
        client.get("programs/999")

    assert exc_info.value.status_code == 404


def test_empty_response_returns_none(fake_config):
    session = MagicMock()
    session.headers = {}
    session.request.return_value = _make_response(json_body=None)
    session.request.return_value.content = b""
    client = ZenGRCClient(fake_config, session=session)

    assert client.delete("programs/1") is None
