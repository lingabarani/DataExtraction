"""Static validation for the approved local foundation Compose definition."""

from pathlib import Path

import yaml


def test_local_compose_has_required_foundation_services() -> None:
    compose_path = Path(__file__).resolve().parents[2] / "deployments/local/compose.yaml"
    document = yaml.safe_load(compose_path.read_text(encoding="utf-8"))
    services = document["services"]
    assert {"postgres", "temporal", "object-store"} <= set(services)
    assert services["postgres"]["healthcheck"]
    assert services["temporal"]["healthcheck"]
    dynamic_config = services["temporal"]["environment"]["DYNAMIC_CONFIG_FILE_PATH"]
    assert dynamic_config == "/etc/temporal/config/dynamicconfig/development.yaml"
    assert any(volume.endswith(f":{dynamic_config}:ro") for volume in services["temporal"]["volumes"])
    assert services["object-store"]["profiles"] == ["object-store"]
    assert "DEX_LOCAL_OBJECT_STORE_ACCESS_KEY-" in services["object-store"]["environment"]["MINIO_ROOT_USER"]
    assert "POSTGRES_PASSWORD" in services["postgres"]["environment"]
