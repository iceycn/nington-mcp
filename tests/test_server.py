import os

from nington_mcp.server import handle_tool


def test_missing_activation_code(monkeypatch):
    monkeypatch.delenv("NINGTON_ACTIVATION_CODE", raising=False)
    result = handle_tool("nington_generate_totp", {})
    assert result["ok"] is False
    assert "NINGTON_ACTIVATION_CODE" in result["error"]


def test_invalid_activation_code(monkeypatch):
    monkeypatch.delenv("NINGTON_ACTIVATION_CODE", raising=False)
    result = handle_tool("nington_generate_totp", {"activation_code": "not-base64"})
    assert result["ok"] is False


def test_env_is_not_required_when_argument_is_present(monkeypatch):
    monkeypatch.setenv("NINGTON_ACTIVATION_CODE", "")
    result = handle_tool("nington_generate_totp", {"activation_code": ""})
    assert result["ok"] is False
    assert os.environ.get("NINGTON_ACTIVATION_CODE", "") == ""
