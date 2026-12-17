import json
import pytest
from checksum_guard.core import (hash_file, scan, compare, write_manifest,
                                 load_manifest, render_report)


def make_tree(tmp_path):
    (tmp_path / "a.txt").write_text("hello", encoding="utf-8")
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / "b.txt").write_text("world", encoding="utf-8")
    return tmp_path


def test_scan_and_hash(tmp_path):
    make_tree(tmp_path)
    m = scan(str(tmp_path))
    assert set(m) == {"a.txt", "sub/b.txt"}
    assert m["a.txt"] == hash_file(tmp_path / "a.txt")
    assert len(m["a.txt"]) == 64


def test_scan_exclude(tmp_path):
    make_tree(tmp_path)
    m = scan(str(tmp_path), excludes=["sub"])
    assert "a.txt" in m and "sub/b.txt" not in m


def test_compare():
    before = {"a": "1", "b": "2", "c": "3"}
    after = {"a": "1", "b": "9", "d": "4"}
    d = compare(before, after)
    assert d == {"added": ["d"], "removed": ["c"], "modified": ["b"]}


def test_manifest_roundtrip(tmp_path):
    p = tmp_path / "m.json"
    write_manifest({"a": "abc"}, str(p))
    assert load_manifest(str(p)) == {"a": "abc"}


def test_load_manifest_rejects_list(tmp_path):
    p = tmp_path / "bad.json"
    p.write_text("[]", encoding="utf-8")
    with pytest.raises(ValueError):
        load_manifest(str(p))


def test_scan_bad_dir():
    with pytest.raises(ValueError):
        scan("/definitely/not/a/dir/xyz")


def test_render_report():
    txt = render_report({"added": ["x"], "removed": [], "modified": []})
    assert "added" in txt and "x" in txt
