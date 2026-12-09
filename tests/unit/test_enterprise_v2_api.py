"""Local V2 gateway wiring and authenticated tenant boundary tests."""
from unittest.mock import Mock

import pytest
from fastapi.testclient import TestClient

from packages.api.dependencies import UserPrincipal, get_current_user
from packages.api.main import create_app
from packages.enterprise_v2 import api
from packages.infrastructure.config_manager import ConfigManager


@pytest.fixture
def local_app(monkeypatch):
    monkeypatch.setenv("ENABLE_LOCAL_V2_API", "true")
    monkeypatch.setenv("AUTH_REQUIRED", "true")
    monkeypatch.setattr(ConfigManager, "is_production", property(lambda self: False))
    return create_app()


def test_local_api_is_disabled_by_default(monkeypatch):
    monkeypatch.delenv("ENABLE_LOCAL_V2_API", raising=False)
    app = create_app()
    assert "/api/v2/companies" not in app.openapi()["paths"]


def test_local_api_cannot_be_enabled_in_production(monkeypatch):
    monkeypatch.setenv("ENABLE_LOCAL_V2_API", "true")
    monkeypatch.setattr(ConfigManager, "is_production", property(lambda self: True))
    with pytest.raises(RuntimeError, match="not approved for production"):
        create_app()


def test_company_search_requires_auth(local_app):
    response = TestClient(local_app).get("/api/v2/companies", params={"q": "Clinic"})
    assert response.status_code == 401


def test_company_search_uses_authenticated_workspace(local_app, monkeypatch):
    principal = UserPrincipal(id="fixture", email="user@example.invalid", name="Fixture",
                              workspace_id="tenant-a", is_admin=False)
    local_app.dependency_overrides[get_current_user] = lambda: principal
    search = Mock(return_value=[])
    monkeypatch.setattr(api, "search", search)
    response = TestClient(local_app).get("/api/v2/companies", params={"q": "Clinic", "tenant_id": "tenant-b"})
    assert response.status_code == 200
    search.assert_called_once_with("tenant-a", "Clinic", 20)


def test_ingestion_rejects_injected_tenant_field():
    from pydantic import ValidationError
    from datetime import datetime, timezone
    with pytest.raises(ValidationError):
        api.ObservationInput(source_id="registry", external_id="fixture", company_name="Example",
                             country="US", collected_at=datetime.now(timezone.utc), tenant_id="tenant-b")
