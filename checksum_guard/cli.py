"""Command-line interface for ChecksumGuard."""
from __future__ import annotations

import argparse
import json
import sys
from typing import Optional

from .core import scan, compare, write_manifest, load_manifest, render_report

__version__ = "0.2.0"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cguard",
        description="Create and verify SHA-256 file-integrity manifests.",
    )
    parser.add_argument("--version", action="version", version=f"cguard {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    init = sub.add_parser("init", help="create a manifest for a directory")
    init.add_argument("directory")
    init.add_argument("-o", "--output", required=True, help="manifest JSON path")
    init.add_argument("--exclude", action="append", default=[], help="exclude a name (repeatable)")

    check = sub.add_parser("check", help="compare a directory against a manifest")
    check.add_argument("directory")
    check.add_argument("manifest")
    check.add_argument("--exclude", action="append", default=[])
    check.add_argument("-f", "--format", choices=["text", "json"], default="text")
    check.add_argument("--fail-on-drift", action="store_true",
                       help="exit 1 if any added/removed/modified file (for CI)")

    dup = sub.add_parser("duplicates", help="find duplicate files by hash (v0.2)")
    dup.add_argument("directory")
    dup.add_argument("--exclude", action="append", default=[])
    return parser


def main(argv: Optional[list] = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "duplicates":
        from .dedupe import find_duplicates, wasted_bytes
        try:
            dups = find_duplicates(args.directory, args.exclude)
        except ValueError as exc:
            print(f"error: {exc}", file=sys.stderr)
            return 2
        print(json.dumps({"groups": dups,
                          "groups_count": len(dups),
                          "wasted_bytes": wasted_bytes(args.directory, dups)},
                         indent=2))
        return 0
    try:
        if args.command == "init":
            manifest = scan(args.directory, args.exclude)
            write_manifest(manifest, args.output)
            print(f"Manifest written: {len(manifest)} files -> {args.output}")
            return 0
        if args.command == "check":
            before = load_manifest(args.manifest)
            after = scan(args.directory, args.exclude)
            delta = compare(before, after)
            if args.format == "json":
                print(json.dumps(delta, indent=2))
            else:
                print(render_report(delta))
            if args.fail_on_drift and any(delta.values()):
                return 1
            return 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
