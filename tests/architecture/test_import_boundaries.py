"""Static checks for target dependency direction."""

from __future__ import annotations

import ast
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
CORE = ROOT / "packages" / "core" / "src"
FORBIDDEN_CORE_PREFIXES = ("packages.api", "packages.infrastructure", "boto3", "psycopg2")


def _imports(path: Path) -> list[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    values: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            values.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            values.append(node.module)
    return values


def test_core_has_no_infrastructure_or_legacy_imports():
    violations = []
    for path in CORE.rglob("*.py"):
        for imported in _imports(path):
            if imported == "packages" or imported.startswith(FORBIDDEN_CORE_PREFIXES):
                violations.append(f"{path}: {imported}")
    assert not violations, "\n".join(violations)


def test_target_service_public_interfaces_are_not_allowed_to_import_apps():
    violations = []
    for path in (ROOT / "services").glob("*/src/**/*.py"):
        for imported in _imports(path):
            if imported == "apps" or imported.startswith("apps."):
                violations.append(f"{path}: {imported}")
    assert not violations, "\n".join(violations)
