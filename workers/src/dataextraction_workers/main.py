"""CLI entrypoint for validating the common target worker runtime."""

from __future__ import annotations

import argparse
from pathlib import Path

from .bootstrap import WorkerBootstrap


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Validate DataExtraction worker configuration")
    parser.add_argument("--configuration-dir", type=Path, required=True)
    parser.add_argument("--pool-config", type=Path, required=True)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    bootstrap = WorkerBootstrap.load(args.configuration_dir, args.pool_config)
    snapshot = bootstrap.start()
    print(f"worker_state={snapshot.state} registered_pools={snapshot.registered_pools}")
    return 0 if snapshot.ready else 1


if __name__ == "__main__":
    raise SystemExit(main())
