from __future__ import annotations

import argparse
import json
from pathlib import Path

from testgap.scanner import default_scaffold_path
from testgap.scanner import scan_project
from testgap.scanner import scaffold_missing_tests


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="testgap",
        description="Find Python source files that do not appear to have matching tests.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    scan_parser = subparsers.add_parser("scan", help="Scan a project for missing tests.")
    scan_parser.add_argument("path", nargs="?", default=".", help="Project root to scan.")
    scan_parser.add_argument("--json", action="store_true", help="Emit JSON output.")

    scaffold_parser = subparsers.add_parser("scaffold", help="Create placeholder tests.")
    scaffold_parser.add_argument("path", nargs="?", default=".", help="Project root to scan.")
    scaffold_parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Show which files would be created without writing them.",
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    root = Path(args.path).resolve()

    if args.command == "scan":
        return _run_scan(root, emit_json=args.json)
    if args.command == "scaffold":
        return _run_scaffold(root, dry_run=args.dry_run)

    parser.error(f"Unknown command: {args.command}")
    return 2


def _run_scan(root: Path, emit_json: bool) -> int:
    result = scan_project(root)

    if emit_json:
        payload = {
            "root": str(result.root),
            "source_count": len(result.sources),
            "untested_count": len(result.untested),
            "untested": [
                {
                    "source": str(status.source.relative_to(result.root)),
                    "suggested_test": str(default_scaffold_path(status.source, result.root).relative_to(result.root)),
                }
                for status in result.untested
            ],
        }
        print(json.dumps(payload, indent=2))
        return 1 if result.untested else 0

    print(f"Scanned {len(result.sources)} Python source files under {result.root}")

    if not result.untested:
        print("All discovered Python source files appear to have tests.")
        return 0

    print(f"Found {len(result.untested)} file(s) without matching tests:")
    for status in result.untested:
        suggested = default_scaffold_path(status.source, result.root).relative_to(result.root)
        print(f"- {status.source.relative_to(result.root)} -> {suggested}")
    return 1


def _run_scaffold(root: Path, dry_run: bool) -> int:
    created = scaffold_missing_tests(root, dry_run=dry_run)

    if not created:
        print("Nothing to scaffold.")
        return 0

    action = "Would create" if dry_run else "Created"
    for path in created:
        print(f"{action} {path.relative_to(root)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

