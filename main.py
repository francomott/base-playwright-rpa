"""Project entry point for running isolated RPA flows."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent
SRC_DIR = ROOT_DIR / "src"

if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from core.runner import RpaRunner


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line parser."""
    parser = argparse.ArgumentParser(description="Run RPA flows.")
    parser.add_argument(
        "--environment",
        default=None,
        help="Target environment name. Falls back to APP_ENV from .env.",
    )
    parser.add_argument(
        "--rpa",
        help="Run a single RPA flow by registry name.",
    )
    parser.add_argument(
        "--rpas",
        nargs="+",
        help="Run multiple RPA flows by registry name.",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Run all enabled RPA flows from configuration.",
    )
    parser.add_argument(
        "--workers",
        type=int,
        default=1,
        help="Number of worker processes for multi-flow execution.",
    )
    return parser


def main() -> int:
    """Parse arguments and delegate execution to the runner."""
    parser = build_parser()
    args = parser.parse_args()

    requested_modes = sum(bool(value) for value in (args.rpa, args.rpas, args.all))
    if requested_modes != 1:
        parser.error("Use exactly one of --rpa, --rpas, or --all.")

    runner = RpaRunner(project_root=ROOT_DIR, environment=args.environment)

    if args.rpa:
        result = runner.run_rpa(args.rpa)
        return 0 if result.success else 1

    if args.rpas:
        results = runner.run_many(args.rpas, max_workers=args.workers)
    else:
        results = runner.run_all_enabled(max_workers=args.workers)

    return 0 if all(result.success for result in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
