"""Regression checks for supplied credentials and role claims."""
from unittest.mock import Mock

import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials
from jose import JWTError, ExpiredSignatureError

from packages.api import dependencies


@pytest.mark.parametrize("error_type", [JWTError, ExpiredSignatureError])
def test_invalid_supplied_token_never_falls_back_to_operator(monkeypatch, error_type):
    monkeypatch.setattr(dependencies.config_manager, "is_auth_required", lambda: False)
    operator = Mock()
    monkeypatch.setattr(dependencies.config_manager, "get_operator_principal_config", operator)
    monkeypatch.setattr(dependencies, "_decode_token", Mock(side_effect=error_type("invalid")))
    with pytest.raises(HTTPException) as exc:
        dependencies.get_current_user(
            Mock(), HTTPAuthorizationCredentials(scheme="Bearer", credentials="invalid"), None
        )
    assert exc.value.status_code == 401
    operator.assert_not_called()


@pytest.mark.parametrize("claim", ["false", "true", 1, None, False])
def test_non_boolean_true_role_claim_cannot_grant_admin(monkeypatch, claim):
    monkeypatch.setattr(
        dependencies, "_decode_token",
        lambda token: {"sub": "user@example.invalid", "workspace_id": "tenant-a", "is_admin": claim},
    )
    principal = dependencies.get_current_user(
        Mock(), HTTPAuthorizationCredentials(scheme="Bearer", credentials="fixture"), None
    )
    assert not principal.is_admin
    with pytest.raises(HTTPException) as exc:
        dependencies.require_admin(principal)
    assert exc.value.status_code == 403


def test_explicit_boolean_admin_claim_is_preserved(monkeypatch):
    monkeypatch.setattr(
        dependencies, "_decode_token",
        lambda token: {"sub": "user@example.invalid", "workspace_id": "tenant-a", "is_admin": True},
    )
    principal = dependencies.get_current_user(
        Mock(), HTTPAuthorizationCredentials(scheme="Bearer", credentials="fixture"), None
    )
    assert dependencies.require_admin(principal) == principal


@pytest.mark.parametrize("workspace", [None, "", "  ", 123, ["tenant-a"]])
def test_missing_or_malformed_workspace_is_rejected(monkeypatch, workspace):
    monkeypatch.setattr(dependencies, "_decode_token", lambda token: {
        "sub": "user@example.invalid", "workspace_id": workspace,
    })
    with pytest.raises(HTTPException) as exc:
        dependencies.get_current_user(
            Mock(), HTTPAuthorizationCredentials(scheme="Bearer", credentials="fixture"), None
        )
    assert exc.value.status_code == 401


def test_profile_refresh_preserves_workspace(monkeypatch):
    from packages.api.routers import auth_router
    signer = Mock(return_value="fixture")
    monkeypatch.setattr(auth_router, "_build_token", signer)
    principal = dependencies.UserPrincipal(
        id="fixture", email="user@example.invalid", name="Fixture",
        workspace_id="tenant-b",
    )
    response = auth_router.get_current_user_profile(principal)
    assert response.workspace.id == "tenant-b"
    assert signer.call_args.kwargs["workspace_id"] == "tenant-b"


def test_jwt_requires_expiration_and_subject(monkeypatch):
    decoder = Mock(return_value={})
    monkeypatch.setattr(dependencies.jwt, "decode", decoder)
    monkeypatch.setattr(dependencies.config_manager, "get_jwt_algorithm", lambda: "HS256")
    monkeypatch.setattr(dependencies.config_manager, "get_jwt_secret", lambda: "fixture")
    dependencies._decode_token("fixture")
    assert decoder.call_args.kwargs["options"] == {"require_exp": True, "require_sub": True}
