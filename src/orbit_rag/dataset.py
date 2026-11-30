import hashlib
import re
import tomllib
from dataclasses import asdict, dataclass
from datetime import date
from pathlib import Path

from orbit_rag.config import ROOT, AppError

CHUNKER_VERSION = "headings-1200-overlap160-v1"
REQUIRED = {"id", "title", "category", "version", "updated", "source", "license", "language"}


@dataclass(frozen=True)
class Chunk:
    id: str
    doc_id: str
    title: str
    section: str
    text: str
    source: str
    category: str
    version: str
    updated: str

    def payload(self) -> dict:
        return asdict(self)


def windows(text: str, size: int = 1200, overlap: int = 160) -> list[str]:
    """Keep short sections whole; split long ones with bounded, overlapping windows."""
    if size <= overlap or overlap < 0:
        raise ValueError("Window size must exceed a nonnegative overlap")
    result = []
    start = 0
    while start < len(text):
        end = min(start + size, len(text))
        if end < len(text):
            boundary = text.rfind(" ", start + size // 2, end)
            if boundary > start + overlap:
                end = boundary
        part = text[start:end].strip()
        if part:
            result.append(part)
        if end == len(text):
            break
        start = end - overlap
    return result


def load_dataset(directory: Path) -> tuple[list[Chunk], str, int]:
    paths = sorted(directory.glob("*.md"))
    if not paths:
        raise AppError(f"В {directory} нет исходных Markdown-документов.")
    digest = hashlib.sha256(CHUNKER_VERSION.encode())
    chunks = []
    seen = set()
    for path in paths:
        raw = path.read_bytes()
        digest.update(path.name.encode() + b"\0" + raw + b"\0")
        try:
            _, front, body = raw.decode("utf-8-sig").split("+++", 2)
            metadata = tomllib.loads(front)
            if not REQUIRED <= metadata.keys():
                raise ValueError(f"Missing fields: {sorted(REQUIRED - metadata.keys())}")
            if any(not isinstance(metadata[key], str) or not metadata[key] for key in REQUIRED):
                raise ValueError("Metadata fields must be nonempty strings")
            date.fromisoformat(metadata["updated"])
            if metadata["id"] in seen:
                raise ValueError("Duplicate document id")
            seen.add(metadata["id"])
            if not re.search(r"^## .+", body, re.MULTILINE):
                raise ValueError("Document needs at least one ## section")
        except (ValueError, UnicodeError) as exc:
            raise AppError(f"Некорректный датасет: {path.name}: {exc}") from exc
        sections = re.split(r"^## (.+)\s*$", body, flags=re.MULTILINE)
        for section_number in range(1, len(sections), 2):
            section = sections[section_number].strip()
            parts = windows(sections[section_number + 1].strip())
            if not parts:
                raise AppError(f"Пустой раздел {section!r} в {path.name}")
            for part_number, text in enumerate(parts):
                chunks.append(
                    Chunk(
                        id=f"{metadata['id']}:{section_number // 2 + 1}:{part_number + 1}",
                        doc_id=metadata["id"],
                        title=metadata["title"],
                        section=section,
                        text=text,
                        source=(
                            path.resolve().relative_to(ROOT).as_posix()
                            if path.resolve().is_relative_to(ROOT)
                            else path.resolve().as_posix()
                        ),
                        category=metadata["category"],
                        version=metadata["version"],
                        updated=metadata["updated"],
                    )
                )
    return chunks, digest.hexdigest(), len(paths)
