"""Duplicate-file detection added after the initial release."""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from typing import Dict, List

from .core import hash_file


def find_duplicates(root: str, excludes: List[str] | None = None) -> Dict[str, List[str]]:
    """Group files by hash; return only groups with more than one member."""
    base = Path(root)
    if not base.is_dir():
        raise ValueError(f"not a directory: {root}")
    excl = set(excludes or [])
    groups: Dict[str, List[str]] = defaultdict(list)
    for path in sorted(base.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(base).as_posix()
        if rel in excl or any(part in excl for part in Path(rel).parts):
            continue
        groups[hash_file(path)].append(rel)
    return {h: paths for h, paths in groups.items() if len(paths) > 1}


def wasted_bytes(root: str, duplicates: Dict[str, List[str]]) -> int:
    """Sum of redundant bytes across duplicate groups (all but one copy)."""
    base = Path(root)
    total = 0
    for paths in duplicates.values():
        first = base / paths[0]
        size = first.stat().st_size if first.exists() else 0
        total += size * (len(paths) - 1)
    return total
