from forecasting.config import Settings


def test_environment_overrides_defaults(monkeypatch):
    monkeypatch.setenv("DEFAULT_COUNTRY", "HU")
    assert Settings(_env_file=None).default_country == "HU"


def test_secrets_are_hidden_when_printed():
    assert "top-secret" not in repr(Settings(_env_file=None, entsoe_api_key="top-secret"))
