"""Temporal workflow determinism boundary checks."""

from __future__ import annotations

import ast
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
WORKFLOWS = ROOT / "orchestration" / "temporal" / "src"
FORBIDDEN = {"boto3", "httpx", "requests", "psycopg2", "asyncpg", "duckdb"}


def test_workflows_do_not_import_external_io_clients():
    violations = []
    for path in WORKFLOWS.glob("**/workflows/*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            imported = None
            if isinstance(node, ast.Import):
                imported = [alias.name.split(".", 1)[0] for alias in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported = [node.module.split(".", 1)[0]]
            if imported and FORBIDDEN.intersection(imported):
                violations.append(f"{path}: {sorted(FORBIDDEN.intersection(imported))}")
    assert not violations, "\n".join(violations)
