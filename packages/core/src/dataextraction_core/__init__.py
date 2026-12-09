"""Core Configuration & Secrets Primitives."""
from packages.infrastructure.config_manager import ConfigurationError, config_manager
from packages.infrastructure.key_vault import get_secrets_manager
__all__ = ["ConfigurationError", "config_manager", "get_secrets_manager"]
