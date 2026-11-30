import json
from dataclasses import replace

import pytest

from orbit_rag.config import ROOT, AppError, Settings
from orbit_rag.dataset import load_dataset, windows


def test_dataset_and_annotations_are_consistent():
    chunks, fingerprint, documents = load_dataset(Settings().data_dir)
    assert documents == 10
    assert len(chunks) == 30
    assert len(fingerprint) == 64
    ids = {chunk.id for chunk in chunks}
    assert len(ids) == len(chunks)
    assert all(len(chunk.text) <= 1200 for chunk in chunks)
    for path in (ROOT / "data").glob("*.jsonl"):
        for line in path.read_text(encoding="utf-8").splitlines():
            case = json.loads(line)
            assert set(case["expected_chunks"]) <= ids
            assert bool(case["expected_chunks"]) == case["answerable"]


def test_long_chunk_windows_preserve_all_text():
    text = " ".join(f"word{i:04d}" for i in range(2000))
    parts = windows(text)
    assert len(parts) > 1
    assert all(len(part) <= 1200 for part in parts)
    # Every full word must survive in at least one overlapping window.
    assert set(text.split()) <= set(" ".join(parts).split())


def test_large_overlap_always_makes_progress():
    parts = windows("alpha beta gamma delta", size=10, overlap=9)
    assert parts
    assert parts[-1].endswith("delta")
    assert len(parts) <= 22


def test_invalid_and_duplicate_metadata_are_rejected(tmp_path):
    source = next(Settings().data_dir.glob("*.md")).read_text(encoding="utf-8")
    (tmp_path / "one.md").write_text(source, encoding="utf-8")
    (tmp_path / "two.md").write_text(source, encoding="utf-8")
    with pytest.raises(AppError, match="Duplicate document"):
        load_dataset(tmp_path)


def test_content_change_changes_fingerprint(tmp_path):
    source = next(Settings().data_dir.glob("*.md")).read_text(encoding="utf-8")
    path = tmp_path / "one.md"
    path.write_text(source, encoding="utf-8")
    _, before, _ = load_dataset(tmp_path)
    path.write_text(source + "\nA new condition.\n", encoding="utf-8")
    _, after, _ = load_dataset(tmp_path)
    assert before != after


def test_invalid_settings(monkeypatch):
    monkeypatch.setenv("ORBIT_TOP_K", "0")
    with pytest.raises(AppError):
        Settings.from_env()
    monkeypatch.setenv("ORBIT_TOP_K", "four")
    with pytest.raises(AppError):
        Settings.from_env()


def test_dataset_absent(tmp_path):
    settings = replace(Settings(), data_dir=tmp_path)
    with pytest.raises(AppError, match="No source Markdown"):
        load_dataset(settings.data_dir)
