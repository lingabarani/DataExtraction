"""Authenticated V2 observation ingestion and tenant-scoped trusted search.

This API is a narrow vertical slice, not a complete implementation of the
seven enterprise service boundaries or the approved identity provider.
"""
from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, ConfigDict, Field

from packages.api.dependencies import UserPrincipal, get_current_user, require_admin

from .models import Observation
from .policy import ValidationPolicy
from .repository import publish, search
from .stages import execute_stages

router = APIRouter(prefix="/api/v2", tags=["enterprise-v2"])


class ObservationInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_id: str = Field(min_length=1, max_length=128)
    external_id: str = Field(min_length=1, max_length=256)
    company_name: str = Field(min_length=1, max_length=512)
    country: str = Field(min_length=2, max_length=2)
    domain: str | None = Field(default=None, max_length=255)
    contact_email: str | None = Field(default=None, max_length=320)
    industry: str | None = Field(default=None, max_length=256)
    evidence: dict[str, Any] = Field(default_factory=dict)
    collected_at: datetime


@router.post("/observations")
def ingest_observation(
    body: ObservationInput,
    user: UserPrincipal = Depends(require_admin),
):
    # The tenant is always taken from the authenticated principal.
    # Do not allow callers to submit a tenant_id in this request.
    # Server configuration failures are not malformed client observations.
    policy = ValidationPolicy.from_environment()
    try:
        processed = execute_stages(
            user.workspace_id,
            Observation(**body.model_dump()),
            policy=policy,
        )
    except ValueError as exc:
        # Invalid client observations should not become an internal server error.
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=str(exc),
        ) from exc
    return publish(processed)


@router.get("/companies")
def search_companies(
    q: str = Query(min_length=1, max_length=120),
    limit: int = Query(default=20, ge=1, le=100),
    user: UserPrincipal = Depends(get_current_user),
):
    return {"items": search(user.workspace_id, q, limit)}
