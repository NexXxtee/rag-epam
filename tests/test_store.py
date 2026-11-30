import pytest

from orbit_rag.config import AppError, Settings
from orbit_rag.dataset import load_dataset
from orbit_rag.store import IndexStore


def sample_index(store):
    chunks, fingerprint, _ = load_dataset(Settings().data_dir)
    return store.replace(
        chunks[:2],
        [[1.0, 0.0], [0.0, 1.0]],
        {
            "dataset_hash": fingerprint,
            "documents": 1,
            "embedding_model": "test-only",
            "embedding_digest": "test",
            "created_at": "2026-11-30T00:00:00Z",
        },
    )


def test_qdrant_persists_vectors_and_metadata(tmp_path):
    with IndexStore(tmp_path / "db") as store:
        manifest = sample_index(store)
    # Reopen the database: persistence and ranking use real Qdrant, not a mock.
    with IndexStore(tmp_path / "db") as store:
        assert store.manifest() == manifest
        hits = store.search(manifest, [1.0, 0.0], 2)
        assert hits[0]["id"] == "hours:1:1"
        assert hits[0]["score"] > hits[1]["score"]
        assert "08:00" in hits[0]["text"]
        assert hits[0]["source"].endswith("01_hours.md")


def test_failed_reindex_keeps_previous_active_index(tmp_path, monkeypatch):
    with IndexStore(tmp_path / "db") as store:
        before = sample_index(store)

        def fail(*args, **kwargs):
            raise RuntimeError("simulated failed write")

        monkeypatch.setattr(store.db, "upsert", fail)
        with pytest.raises(RuntimeError, match="simulated"):
            sample_index(store)
        assert store.manifest() == before
        assert store.search(before, [1.0, 0.0], 1)[0]["id"] == "hours:1:1"


def test_dimension_mismatch_is_actionable(tmp_path):
    with IndexStore(tmp_path / "db") as store:
        manifest = sample_index(store)
        with pytest.raises(AppError, match="размерность"):
            store.search(manifest, [1.0, 0.0, 0.0], 1)
