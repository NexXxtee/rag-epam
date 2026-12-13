import math

import httpx

from orbit_rag.config import AppError, Settings


class OllamaClient:
    def __init__(self, settings: Settings, *, transport=None):
        self.settings = settings
        self.http = httpx.Client(
            base_url=settings.ollama_url,
            timeout=settings.timeout,
            trust_env=False,
            transport=transport,
        )

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.http.close()

    def request(self, method: str, path: str, **kwargs) -> dict:
        try:
            response = self.http.request(method, path, **kwargs)
            response.raise_for_status()
            result = response.json()
            if not isinstance(result, dict):
                raise ValueError("Expected a JSON object")
            return result
        except httpx.HTTPStatusError as exc:
            detail = exc.response.text[:400]
            raise AppError(f"Ollama returned HTTP {exc.response.status_code}: {detail}") from exc
        except httpx.TimeoutException as exc:
            raise AppError("Ollama timed out. Increase ORBIT_TIMEOUT.") from exc
        except httpx.RequestError as exc:
            raise AppError("Cannot connect to Ollama. Start Ollama or run ollama serve.") from exc
        except ValueError as exc:
            raise AppError("Ollama returned invalid JSON.") from exc

    def models(self) -> dict[str, str]:
        result = self.request("GET", "/api/tags")
        return {item["name"]: item["digest"] for item in result.get("models", [])}

    def model_digest(self, name: str) -> str:
        candidates = [name, f"{name}:latest"] if ":" not in name else [name]
        available = self.models()
        for candidate in candidates:
            if candidate in available:
                return available[candidate]
        raise AppError(f"Model {name} was not found. Run: ollama pull {name}")

    def embed(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        result = self.request(
            "POST",
            "/api/embed",
            json={
                "model": self.settings.embedding_model,
                "input": texts,
                "truncate": False,
            },
        )
        vectors = result.get("embeddings")
        try:
            if not isinstance(vectors, list) or len(vectors) != len(texts):
                raise ValueError("Wrong number of embeddings")
            dim = len(vectors[0])
            if not dim:
                raise ValueError("Empty embedding")
            for vector in vectors:
                if len(vector) != dim or not all(math.isfinite(x) for x in vector):
                    raise ValueError("Invalid vector")
                if not any(x != 0 for x in vector):
                    raise ValueError("Zero vector")
        except (ValueError, TypeError, IndexError) as exc:
            raise AppError("Ollama returned invalid embeddings.") from exc
        return vectors

    def embed_documents(self, chunks) -> list[list[float]]:
        return self.embed(
            [f"title: {chunk.title} — {chunk.section} | text: {chunk.text}" for chunk in chunks]
        )

    def embed_query(self, text: str) -> list[float]:
        return self.embed_queries([text])[0]

    def embed_queries(self, texts: list[str]) -> list[list[float]]:
        return self.embed([f"task: search result | query: {text}" for text in texts])

    def chat(self, messages: list[dict[str, str]]) -> str:
        result = self.request(
            "POST",
            "/api/chat",
            json={
                "model": self.settings.chat_model,
                "messages": messages,
                "stream": False,
                "think": False,
                "options": {"temperature": 0, "seed": 42, "num_ctx": 8192, "num_predict": 700},
            },
        )
        answer = result.get("message", {}).get("content", "").strip()
        if not answer:
            raise AppError("The LLM returned an empty answer.")
        if result.get("done_reason") == "length":
            raise AppError(
                "The LLM answer was truncated by the generation limit. Shorten your question."
            )
        return answer
