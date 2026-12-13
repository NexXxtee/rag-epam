import os
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class AppError(Exception):
    """An actionable error that can be shown in either UI."""


@dataclass(frozen=True)
class Settings:
    data_dir: Path = ROOT / "data" / "sources"
    db_path: Path = ROOT / ".local" / "qdrant"
    ollama_url: str = "http://127.0.0.1:11434"
    embedding_model: str = "embeddinggemma:300m"
    chat_model: str = "qwen3.5:4b"
    top_k: int = 4
    min_score: float = 0.40
    timeout: float = 180.0
    retrieval_mode: str = "baseline"

    @classmethod
    def from_env(cls) -> "Settings":
        try:
            value = cls(
                data_dir=Path(os.getenv("ORBIT_DATA_DIR", str(cls.data_dir))),
                db_path=Path(os.getenv("ORBIT_DB_PATH", str(cls.db_path))),
                ollama_url=os.getenv("ORBIT_OLLAMA_URL", cls.ollama_url).rstrip("/"),
                embedding_model=os.getenv("ORBIT_EMBED_MODEL", cls.embedding_model),
                chat_model=os.getenv("ORBIT_CHAT_MODEL", cls.chat_model),
                top_k=int(os.getenv("ORBIT_TOP_K", str(cls.top_k))),
                retrieval_mode=os.getenv("ORBIT_RETRIEVAL_MODE", cls.retrieval_mode),
                min_score=float(os.getenv("ORBIT_MIN_SCORE", str(cls.min_score))),
                timeout=float(os.getenv("ORBIT_TIMEOUT", str(cls.timeout))),
            )
        except ValueError as exc:
            raise AppError(
                "Check the numeric values of the ORBIT_* environment variables."
            ) from exc
        if not 1 <= value.top_k <= 8 or not -1 <= value.min_score <= 1 or value.timeout <= 0:
            raise AppError(
                "TOP_K must be 1–8, MIN_SCORE must be -1 to 1, and TIMEOUT must be positive."
            )
        if value.retrieval_mode not in {"baseline", "focused"}:
            raise AppError("ORBIT_RETRIEVAL_MODE must be baseline or focused.")
        return value
