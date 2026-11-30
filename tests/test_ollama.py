import json

import httpx
import pytest

from orbit_rag.config import AppError, Settings
from orbit_rag.ollama import OllamaClient


def test_embeddings_use_actual_http_api_contract():
    def handler(request):
        data = json.loads(request.content)
        assert request.url.path == "/api/embed"
        assert data["truncate"] is False
        assert data["input"] == ["task: search result | query: тест"]
        return httpx.Response(200, json={"embeddings": [[0.2, 0.8]]})

    with OllamaClient(Settings(), transport=httpx.MockTransport(handler)) as client:
        assert client.embed_query("тест") == [0.2, 0.8]


@pytest.mark.parametrize("vectors", [[], [[0, 0]], [[1, 2], [1]], [["bad"]]])
def test_invalid_embedding_response(vectors):
    transport = httpx.MockTransport(lambda _: httpx.Response(200, json={"embeddings": vectors}))
    with OllamaClient(Settings(), transport=transport) as client:
        with pytest.raises(AppError, match="некорректные embeddings"):
            client.embed(["text"])


def test_chat_and_missing_model_errors():
    transport = httpx.MockTransport(lambda _: httpx.Response(404, json={"error": "model missing"}))
    with OllamaClient(Settings(), transport=transport) as client:
        with pytest.raises(AppError, match="404"):
            client.chat([{"role": "user", "content": "hello"}])


def test_truncated_chat_is_not_presented_as_complete():
    transport = httpx.MockTransport(
        lambda _: httpx.Response(
            200,
            json={
                "message": {"content": "Incomplete answer [1]"},
                "done_reason": "length",
            },
        )
    )
    with OllamaClient(Settings(), transport=transport) as client:
        with pytest.raises(AppError, match="обрезан"):
            client.chat([])
