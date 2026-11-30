import argparse
import json
import sys
from pathlib import Path

from orbit_rag.config import ROOT, AppError, Settings
from orbit_rag.dataset import load_dataset
from orbit_rag.evaluation import evaluate
from orbit_rag.ollama import OllamaClient
from orbit_rag.pipeline import ask, ingest, retrieve
from orbit_rag.store import IndexStore


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Орбита: полностью локальный RAG")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("doctor", help="Проверить Ollama, модели и исходные документы")
    commands.add_parser("stats", help="Показать состояние персистентного индекса")
    commands.add_parser("validate", help="Проверить исходные документы без Ollama")
    ingestion = commands.add_parser("ingest", help="Заполнить Qdrant реальными embeddings")
    ingestion.add_argument("--rebuild", action="store_true")
    for name in ("ask", "search"):
        question = commands.add_parser(name)
        question.add_argument("question")
        if name == "ask":
            question.add_argument("--no-rag", action="store_true")
    evaluation = commands.add_parser("evaluate", help="Проверить поиск на размеченных вопросах")
    evaluation.add_argument("--with-answers", action="store_true")
    evaluation.add_argument("--output", type=Path)
    evaluation.add_argument("--questions", type=Path, default=ROOT / "data" / "evaluation.jsonl")
    args = parser.parse_args()
    try:
        settings = Settings.from_env()
        if args.command == "doctor":
            chunks, _, documents = load_dataset(settings.data_dir)
            with OllamaClient(settings) as ollama:
                result = {
                    "ollama": settings.ollama_url,
                    "embedding_model": settings.embedding_model,
                    "embedding_digest": ollama.model_digest(settings.embedding_model),
                    "chat_model": settings.chat_model,
                    "chat_digest": ollama.model_digest(settings.chat_model),
                    "documents": documents,
                    "chunks": len(chunks),
                }
        elif args.command == "validate":
            chunks, fingerprint, documents = load_dataset(settings.data_dir)
            result = {"documents": documents, "chunks": len(chunks), "dataset_hash": fingerprint}
        elif args.command == "stats":
            with IndexStore(settings.db_path) as store:
                result = store.manifest()
        elif args.command == "ingest":
            result = ingest(settings, args.rebuild)
        elif args.command == "search":
            result = retrieve(args.question, settings)
        elif args.command == "ask":
            result = ask(args.question, settings, use_rag=not args.no_rag)
        else:
            result = evaluate(settings, args.questions, args.with_answers)
            if args.output:
                args.output.parent.mkdir(parents=True, exist_ok=True)
                args.output.write_text(
                    json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
                )
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (AppError, OSError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
