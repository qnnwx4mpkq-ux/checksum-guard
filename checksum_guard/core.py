"""SHA-256 file-integrity manifests with drift detection."""
from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Dict, List

__all__ = ["hash_file", "scan", "compare", "write_manifest", "load_manifest", "render_report"]


def hash_file(path: Path, chunk: int = 65536) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            block = fh.read(chunk)
            if not block:
                break
            h.update(block)
    return h.hexdigest()


def scan(root: str, excludes: List[str] | None = None) -> Dict[str, str]:
    """Return {relative_path: sha256} for every file under `root`."""
    base = Path(root)
    if not base.is_dir():
        raise ValueError(f"not a directory: {root}")
    excl = set(excludes or [])
    manifest: Dict[str, str] = {}
    for path in sorted(base.rglob("*")):
        if not path.is_file():
            continue
        rel = path.relative_to(base).as_posix()
        if rel in excl or any(part in excl for part in Path(rel).parts):
            continue
        manifest[rel] = hash_file(path)
    return manifest


def compare(before: Dict[str, str], after: Dict[str, str]) -> Dict[str, List[str]]:
    """Return added / removed / modified file lists."""
    kb, ka = set(before), set(after)
    return {
        "added": sorted(ka - kb),
        "removed": sorted(kb - ka),
        "modified": sorted(k for k in kb & ka if before[k] != after[k]),
    }


def write_manifest(manifest: Dict[str, str], path: str) -> None:
    import json
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(manifest, fh, indent=2, sort_keys=True)


def load_manifest(path: str) -> Dict[str, str]:
    import json
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict):
        raise ValueError("manifest must be a JSON object")
    return {str(k): str(v) for k, v in data.items()}


def render_report(delta: Dict[str, List[str]]) -> str:
    lines = ["ChecksumGuard Integrity Report", "=" * 38]
    for label in ("added", "removed", "modified"):
        items = delta.get(label, [])
        lines.append(f"{label:<9}: {len(items)}")
        for it in items:
            lines.append(f"    - {it}")
    return "\n".join(lines)
