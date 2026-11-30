import json
import threading
import uuid
from pathlib import Path

from qdrant_client import QdrantClient, models

from orbit_rag.config import AppError

_LOCK = threading.RLock()


class IndexStore:
    """A persistent local Qdrant, opened only for the duration of an operation."""

    def __init__(self, path: Path):
        self.path = path
        self.manifest_path = path / "orbit_manifest.json"

    def __enter__(self):
        _LOCK.acquire()
        try:
            self.path.mkdir(parents=True, exist_ok=True)
            self.db = QdrantClient(path=str(self.path))
        except Exception as exc:
            _LOCK.release()
            raise AppError(
                "Cannot open Qdrant. Check the path and permissions; "
                "wait for any other operation on this local database to finish."
            ) from exc
        return self

    def __exit__(self, *_):
        try:
            self.db.close()
        finally:
            _LOCK.release()

    def manifest(self) -> dict:
        if not self.manifest_path.exists():
            raise AppError("The index does not exist. Run: uv run orbit ingest")
        try:
            data = json.loads(self.manifest_path.read_text(encoding="utf-8"))
            required = {
                "collection",
                "dimensions",
                "embedding_model",
                "embedding_digest",
                "dataset_hash",
                "chunks",
                "documents",
                "created_at",
            }
            if not isinstance(data, dict) or not required <= data.keys():
                raise ValueError("Incomplete manifest")
            if not self.db.collection_exists(data["collection"]):
                raise ValueError("Missing collection")
            if self.db.count(data["collection"], exact=True).count != data["chunks"]:
                raise ValueError("Point count mismatch")
            return data
        except (ValueError, TypeError, KeyError) as exc:
            raise AppError("The index is corrupted. Run: uv run orbit ingest --rebuild") from exc

    def replace(self, chunks, vectors, metadata: dict) -> dict:
        """Publish a complete new collection; failures leave the active index intact."""
        if not vectors or len(chunks) != len(vectors):
            raise AppError("The embedding count does not match the chunk count.")
        dimensions = len(vectors[0])
        if not dimensions or any(len(vector) != dimensions for vector in vectors):
            raise AppError("Embedding dimensions are inconsistent.")
        name = f"orbit_{uuid.uuid4().hex}"
        self.db.create_collection(
            name,
            vectors_config=models.VectorParams(
                size=dimensions,
                distance=models.Distance.COSINE,
            ),
        )
        try:
            self.db.upsert(
                name,
                points=[
                    models.PointStruct(
                        id=str(uuid.uuid5(uuid.NAMESPACE_URL, chunk.id)),
                        vector=vector,
                        payload=chunk.payload(),
                    )
                    for chunk, vector in zip(chunks, vectors, strict=True)
                ],
                wait=True,
            )
            if self.db.count(name, exact=True).count != len(chunks):
                raise AppError("Not all chunks were saved to the database.")
            manifest = {
                **metadata,
                "collection": name,
                "dimensions": dimensions,
                "chunks": len(chunks),
            }
            temporary = self.manifest_path.with_suffix(".tmp")
            temporary.write_text(
                json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            temporary.replace(self.manifest_path)
        except Exception:
            self.db.delete_collection(name)
            raise
        # Older complete generations remain on disk for recovery; no destructive cleanup.
        return manifest

    def search(self, manifest: dict, vector: list[float], limit: int) -> list[dict]:
        if len(vector) != manifest["dimensions"]:
            raise AppError("Embedding dimensions have changed. Rebuild the index.")
        result = self.db.query_points(
            collection_name=manifest["collection"],
            query=vector,
            limit=limit,
            with_payload=True,
            with_vectors=False,
        )
        return [{**point.payload, "score": float(point.score)} for point in result.points]
