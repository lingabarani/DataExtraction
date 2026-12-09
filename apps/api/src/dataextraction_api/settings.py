"""API configuration uses the common target-platform loader."""
from pathlib import Path

from dataextraction_core.configuration import Settings, load_settings


def load_api_settings(configuration_dir: Path) -> Settings:
    return load_settings(configuration_dir)
