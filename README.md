# ChecksumGuard

> **File-Integrity Manifests** — snapshot a directory as SHA-256 hashes and detect added / removed / modified files.

## The problem it solves

Release bundles, asset packs and dataset snapshots need a cheap way to prove nothing changed between builds. ChecksumGuard writes a compact JSON manifest and diffs it against the current tree, with a `--fail-on-drift` exit code suitable for CI gates.

## Install

```bash
pip install -e .
```

Python 3.9+, no runtime dependencies.

## Usage

```bash
# Snapshot a directory
cguard init ./assets -o manifest.json --exclude .DS_Store

# Later: verify nothing drifted
cguard check ./assets manifest.json

# CI gate
cguard check ./assets manifest.json --fail-on-drift --format json
```

Exit codes: `0` clean, `1` drift detected **and** `--fail-on-drift` set, `2` invalid input.

## Features

- Streamed SHA-256 hashing (handles large files without loading them into memory).
- Relative POSIX-style paths for portable manifests.
- Repeatable `--exclude` filters; deterministic sorted output.

MIT licensed.

## v0.2 — duplicate detection

`cguard duplicates ./assets` groups files by SHA-256 and reports redundant bytes
(backed by `checksum_guard.dedupe.find_duplicates` / `wasted_bytes`):

```bash
cguard duplicates ./assets
```
