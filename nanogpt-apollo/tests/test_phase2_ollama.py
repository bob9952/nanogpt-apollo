import json

import httpx
import pytest

from apollo_rag.ollama import CHAT_MODEL, DIMENSION, EMBED_MODEL, ContextTooLong, Ollama


def vector(coordinate=0):
    return [1.0 if i == coordinate else 0.0 for i in range(DIMENSION)]


def test_doctor_checks_version_exact_tags_and_digests_without_pulling():
    seen = []

    def respond(request):
        seen.append((request.method, request.url.path))
        return httpx.Response(
            200,
            json={"version": "0.12.fixture"}
            if request.url.path == "/api/version"
            else {
                "models": [
                    {"name": name, "digest": "fixture-" + str(i)} for i, name in enumerate((CHAT_MODEL, EMBED_MODEL))
                ]
            },
        )

    with Ollama(transport=httpx.MockTransport(respond)) as client:
        status = client.doctor()
    assert status["models"][EMBED_MODEL] == "fixture-1"
    assert seen == [("GET", "/api/version"), ("GET", "/api/tags")]


def test_missing_exact_tag_is_actionable():
    def respond(request):
        return httpx.Response(
            200,
            json={
                "version": "fixture",
                "models": [{"name": "qllama/multilingual-e5-small:latest", "digest": "wrong-tag"}],
            },
        )

    with Ollama(transport=httpx.MockTransport(respond)) as client:
        with pytest.raises(RuntimeError, match="install explicitly"):
            client.doctor()
        with pytest.raises(RuntimeError, match="Required embedding model"):
            client.embedding_digest()


def test_embed_sends_exact_input_array_without_truncation():
    seen = []

    def respond(request):
        seen.append(json.loads(request.content))
        return httpx.Response(200, json={"embeddings": [vector(), vector(1)]})

    with Ollama(transport=httpx.MockTransport(respond)) as client:
        values = client.embed(["passage: Original\n input", "query: stock account"])
    assert seen == [
        {"model": EMBED_MODEL, "input": ["passage: Original\n input", "query: stock account"], "truncate": False}
    ]
    assert values[1][1] == 1


@pytest.mark.parametrize(
    "payload",
    [
        {"embeddings": []},
        {"embeddings": [[1, 2]]},
        {"embeddings": [[0] * DIMENSION]},
        {"embeddings": "invalid"},
        {"embeddings": [["invalid"] * DIMENSION]},
    ],
)
def test_invalid_embeddings_are_rejected(payload):
    with Ollama(transport=httpx.MockTransport(lambda request: httpx.Response(200, json=payload))) as client:
        with pytest.raises(RuntimeError, match="embedding"):
            client.embed(["query: test"])


def test_context_error_is_classified_without_echoing_response():
    with Ollama(
        transport=httpx.MockTransport(
            lambda request: httpx.Response(
                400, json={"error": "input length exceeds context length private-fixture-text"}
            )
        )
    ) as client:
        with pytest.raises(ContextTooLong) as error:
            client.embed(["passage: test"])
    assert "private-fixture-text" not in str(error.value)


@pytest.mark.parametrize(
    "endpoint",
    ["http://user:private@localhost:11434", "file:///private", "http://localhost/api", "http://localhost?private=1"],
)
def test_endpoint_rejects_credentials_and_nonroot_urls(endpoint):
    with pytest.raises(ValueError, match="without credentials"):
        Ollama(endpoint)


def test_transport_and_server_errors_do_not_echo_sensitive_details():
    def unavailable(request):
        raise httpx.ConnectError("http://proxy:private@host", request=request)

    with Ollama(transport=httpx.MockTransport(unavailable)) as client:
        with pytest.raises(RuntimeError, match="unreachable") as error:
            client.models()
    assert "private" not in str(error.value)
    with Ollama(
        transport=httpx.MockTransport(lambda request: httpx.Response(500, text="private-server-body"))
    ) as client:
        with pytest.raises(RuntimeError) as error:
            client.models()
    assert "private-server-body" not in str(error.value)


@pytest.mark.parametrize("payload", [[], None, "private-body"])
def test_nonobject_json_is_rejected(payload):
    with Ollama(transport=httpx.MockTransport(lambda request: httpx.Response(200, json=payload))) as client:
        with pytest.raises(RuntimeError, match="invalid JSON"):
            client.models()


def test_custom_embed_model_dimension_and_plain_prefix():
    from apollo_rag.index import ALGORITHM, PLAIN_ALGORITHM, PassageEmbeddings, collection_settings

    seen = []

    def respond(request):
        body = json.loads(request.content)
        seen.append(body)
        if any(len(item) > 40 for item in body["input"]):
            return httpx.Response(400, json={"error": "input length exceeds context length"})
        return httpx.Response(
            200, json={"embeddings": [[1.0 if i == 0 else 0.0 for i in range(1024)] for _ in body["input"]]}
        )

    with Ollama(
        embed_model="bge-m3:latest", dimension=1024, embed_prefix="none", transport=httpx.MockTransport(respond)
    ) as client:
        assert client.passage_input("passage: Section\n\nBody") == "Section\n\nBody"
        assert client.query_input("konto zaliha") == "konto zaliha"
        long_passage = client.passage_input("passage: " + "a" * 36 + "b" * 36)
        pooled = PassageEmbeddings(client).embed_batch([long_passage])
        assert pooled[0].shape == (1024,)
        assert seen[0]["model"] == "bge-m3:latest"
        assert not any(text.startswith("passage: ") for call in seen for text in call["input"])

    manifest = {"corpus_fingerprint": "fp-1"}
    assert collection_settings(manifest, "d1", "manual", 10)["algorithm"] == ALGORITHM
    bge = collection_settings(
        manifest, "d2", "manual", 10, embed_model="bge-m3:latest", dimension=1024, embed_prefix="none"
    )
    assert bge["algorithm"] == PLAIN_ALGORITHM
    assert bge["embedding_model"] == "bge-m3:latest"
    assert bge["dimension"] == 1024


def test_openai_compatible_chat_streams_sse_and_redacts_errors():
    from apollo_rag.remote import OpenAIChat

    seen = []
    sse = (
        'data: {"choices":[{"delta":{"content":"Otvorite "},"finish_reason":null}]}\n\n'
        'data: {"choices":[{"delta":{"content":"LIN001M001 [P1]."},"finish_reason":"stop"}]}\n\n'
        "data: [DONE]\n\n"
    )

    def respond(request):
        seen.append((str(request.url), request.headers.get("authorization"), json.loads(request.content)))
        return httpx.Response(200, text=sse)

    with OpenAIChat(
        "https://generativelanguage.googleapis.com/v1beta/openai",
        chat_model="gemini-2.5-flash",
        api_key="test-secret-key",
        num_ctx=8192,
        num_predict=512,
        transport=httpx.MockTransport(respond),
    ) as chat:
        chunks = list(chat.generate("user prompt", "system prompt"))

    assert seen[0][0] == "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
    assert seen[0][1] == "Bearer test-secret-key"
    assert seen[0][2]["model"] == "gemini-2.5-flash"
    assert "".join(c["response"] for c in chunks) == "Otvorite LIN001M001 [P1]."
    assert chunks[-1]["done"] is True and chunks[-1]["done_reason"] == "stop"

    with OpenAIChat(
        "https://example.invalid/v1",
        chat_model="gemini-2.5-flash",
        api_key="secret-xyz",
        transport=httpx.MockTransport(lambda req: httpx.Response(401, text="secret-xyz invalid")),
    ) as chat:
        with pytest.raises(RuntimeError, match="HTTP 401") as err:
            list(chat.generate("p", "s"))
        assert "secret-xyz" not in str(err.value)
