"""Machine-readable target contract smoke tests."""

from __future__ import annotations

import json
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[2]


def test_json_contracts_are_non_empty_and_closed():
    paths = [
        ROOT / "contracts/event_envelope.json",
        ROOT / "contracts/records/raw_observation.json",
        ROOT / "contracts/manifests/evidence_manifest.json",
        ROOT / "contracts/manifests/publication_manifest.json",
    ]
    for path in paths:
        payload = json.loads(path.read_text(encoding="utf-8"))
        assert payload["type"] == "object"
        assert payload["additionalProperties"] is False
        assert payload["required"]
        assert payload["properties"]


def test_openapi_contract_has_versioned_components():
    payload = yaml.safe_load((ROOT / "contracts/api/openapi.yaml").read_text(encoding="utf-8"))
    assert payload["openapi"] == "3.1.0"
    assert payload["paths"] == {}
    assert set(payload["components"]["schemas"]) >= {"Error", "JobReference", "CursorPage"}
