"""Canonical V2.0 FastAPI ASGI Entrypoint."""
from packages.api.main import app, create_app
__all__ = ["app", "create_app"]
