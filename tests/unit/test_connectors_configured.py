"""Unit tests: every connector correctly reports is_configured() based on env vars."""
import pytest

from src.integrations.registry import CONNECTOR_REGISTRY


@pytest.mark.parametrize("name,cls", list(CONNECTOR_REGISTRY.items()))
def test_connector_unconfigured_by_default(name, cls, monkeypatch):
    """With no env vars set, every connector should report not configured (fail-safe default)."""
    instance = cls()
    assert instance.is_configured() is False


def test_registry_lookup_unknown_raises():
    from src.integrations.registry import get_connector

    with pytest.raises(KeyError):
        get_connector("not_a_real_provider")
