"""Regression checks for production registration and API error disclosure.

The production signup route is deliberately disabled until the approved
durable identity-provider integration is implemented.
"""

from unittest.mock import PropertyMock, patch

import pytest
from fastapi import HTTPException
from fastapi.testclient import TestClient

from packages.api.main import create_app
from packages.api.routers.auth_router import RegisterRequest, register
from packages.infrastructure.config_manager import ConfigManager


def test_production_registration_rejects_unverified_identity():
    payload = RegisterRequest(
        name="Test User",
        email="test@example.invalid",
        password="example-password-for-test-only",
        workspaceName="Test Workspace",
    )
    with patch.object(ConfigManager, "is_production", new_callable=PropertyMock, return_value=True):
        with pytest.raises(HTTPException) as error:
            register(payload)

    assert error.value.status_code == 403
    assert "not available" in error.value.detail.lower()


def test_unexpected_api_exception_does_not_expose_internal_details():
    app = create_app()

    @app.get("/__test_internal_error", include_in_schema=False)
    async def simulate_internal_error():
        raise RuntimeError("INTERNAL_CANARY_DB_PASSWORD_123")

    # Do not initialize external database/Temporal services in this unit test.
    client = TestClient(app, raise_server_exceptions=False)
    response = client.get("/__test_internal_error")

    assert response.status_code == 500
    assert response.json()["detail"] == "An unexpected error occurred."
    assert "INTERNAL_CANARY_DB_PASSWORD_123" not in response.text
