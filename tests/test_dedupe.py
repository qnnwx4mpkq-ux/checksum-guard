import pytest
from checksum_guard.dedupe import find_duplicates, wasted_bytes


def test_find_duplicates(tmp_path):
    (tmp_path / "a.txt").write_text("same", encoding="utf-8")
    (tmp_path / "b.txt").write_text("same", encoding="utf-8")
    (tmp_path / "c.txt").write_text("different", encoding="utf-8")
    dups = find_duplicates(str(tmp_path))
    assert len(dups) == 1
    group = next(iter(dups.values()))
    assert sorted(group) == ["a.txt", "b.txt"]


def test_no_duplicates(tmp_path):
    (tmp_path / "a.txt").write_text("one", encoding="utf-8")
    (tmp_path / "b.txt").write_text("two", encoding="utf-8")
    assert find_duplicates(str(tmp_path)) == {}


def test_wasted_bytes(tmp_path):
    (tmp_path / "a.txt").write_text("12345", encoding="utf-8")
    (tmp_path / "b.txt").write_text("12345", encoding="utf-8")
    dups = find_duplicates(str(tmp_path))
    assert wasted_bytes(str(tmp_path), dups) == 5


def test_bad_dir():
    with pytest.raises(ValueError):
        find_duplicates("/definitely/not/a/dir/xyz")
