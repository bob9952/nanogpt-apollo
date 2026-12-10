"""Remote OpenAI-compatible chat and embedding adapters (Gemini API, Modal vLLM, OpenRouter)."""

import json
import time
from urllib.parse import urlsplit

import httpx

from .ollama import DIMENSION, EMBED_PREFIX, EMBED_PREFIXES, NUM_CTX, NUM_PREDICT, ContextTooLong, normalized_vector


def validate_http_url(endpoint: str, flag: str) -> str:
    try:
        url = urlsplit(endpoint)
        valid = (
            url.scheme in {"http", "https"}
            and url.hostname
            and url.port != 0
            and not url.username
            and not url.password
            and not url.query
            and not url.fragment
        )
    except ValueError:
        valid = False
    if not valid:
        raise ValueError(f"Use an http(s) {flag} without credentials, query, or fragment")
    return endpoint.rstrip("/")


def _retry_wait(response: httpx.Response, attempt: int) -> float:
    retry_after = response.headers.get("retry-after", "").strip()
    try:
        return min(max(float(retry_after), 1.0), 60.0)
    except ValueError:
        return 2.0 * attempt


class OpenAIChat:
    """Minimal OpenAI-compatible streaming chat client (Gemini API, Modal vLLM, OpenRouter, OpenAI)."""

    def __init__(
        self,
        endpoint,
        *,
        chat_model,
        api_key="",
        num_ctx=NUM_CTX,
        num_predict=NUM_PREDICT,
        transport=None,
    ):
        base = validate_http_url(endpoint, "--chat-url")
        if not isinstance(chat_model, str) or not chat_model.strip():
            raise ValueError("--model must be a nonempty chat model name")
        if type(num_ctx) is not int or not 512 <= num_ctx <= 131072:
            raise ValueError("--num-ctx must be between 512 and 131072 tokens")
        if type(num_predict) is not int or not 1 <= num_predict < num_ctx:
            raise ValueError(f"--num-predict must be between 1 and {num_ctx - 1} tokens")
        self.chat_model = chat_model
        self.num_ctx = num_ctx
        self.num_predict = num_predict
        self.completions_url = base if base.endswith("/chat/completions") else f"{base}/chat/completions"
        headers = {"Content-Type": "application/json"}
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"
        self.client = httpx.Client(headers=headers, timeout=httpx.Timeout(120, connect=10), transport=transport)

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.client.close()

    def generate(self, prompt, system):
        """Yield Ollama-shaped records from an OpenAI-compatible SSE stream."""
        payload = {
            "model": self.chat_model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
            "temperature": 0,
            "max_tokens": self.num_predict,
            "stream": True,
        }
        if "generativelanguage.googleapis.com" in self.completions_url and self.chat_model.startswith("gemini-"):
            payload["reasoning_effort"] = "low"
        done = False
        finish_reason = None
        line_number = 0
        try:
            for attempt in range(1, 5):
                with self.client.stream("POST", self.completions_url, json=payload) as response:
                    if response.status_code in (429, 503) and attempt < 4:
                        time.sleep(_retry_wait(response, attempt))
                        continue
                    if response.is_error:
                        raise RuntimeError(
                            f"Chat API HTTP {response.status_code}; check --chat-url, --model, and APOLLO_CHAT_API_KEY / GEMINI_API_KEY"
                        )
                    for line_number, line in enumerate(response.iter_lines(), 1):
                        text_line = line.strip()
                        if not text_line or not text_line.startswith("data:"):
                            continue
                        data = text_line[len("data:") :].strip()
                        if data == "[DONE]":
                            done = True
                            yield {"response": "", "done": True, "done_reason": finish_reason or "stop"}
                            break
                        try:
                            record = json.loads(data)
                        except (ValueError, TypeError):
                            raise RuntimeError(f"Chat API malformed JSON at stream line {line_number}") from None
                        choices = record.get("choices") if isinstance(record, dict) else None
                        if not isinstance(choices, list) or not choices:
                            continue
                        choice = choices[0]
                        if choice.get("finish_reason"):
                            finish_reason = choice["finish_reason"]
                        delta = choice.get("delta") or {}
                        content = delta.get("content") or ""
                        if content:
                            yield {"response": content, "done": False}
                    break
        except httpx.HTTPError as error:
            raise RuntimeError(
                f"Chat API transport failure ({type(error).__name__}) after stream line {line_number}; check --chat-url and network"
            ) from None
        if not done:
            yield {"response": "", "done": True, "done_reason": finish_reason or "stop"}


class OpenAIEmbedder:
    """OpenAI-compatible /embeddings client (works with Gemini Embedding API and vLLM/OpenAI)."""

    def __init__(
        self,
        endpoint,
        *,
        embed_model,
        dimension=DIMENSION,
        embed_prefix=EMBED_PREFIX,
        api_key="",
        transport=None,
    ):
        base = validate_http_url(endpoint, "--embed-url")
        if not isinstance(embed_model, str) or not embed_model.strip():
            raise ValueError("--embed-model must be a nonempty embedding model name")
        if type(dimension) is not int or not 32 <= dimension <= 8192:
            raise ValueError("--embed-dim must be an integer between 32 and 8192")
        if embed_prefix not in EMBED_PREFIXES:
            raise ValueError(f"--embed-prefix must be one of: {', '.join(EMBED_PREFIXES)}")
        self.embed_model = embed_model
        self.dimension = dimension
        self.embed_prefix = embed_prefix
        self.embeddings_url = base if base.endswith("/embeddings") else f"{base}/embeddings"
        headers = {"Content-Type": "application/json"}
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"
        self.client = httpx.Client(headers=headers, timeout=httpx.Timeout(120, connect=10), transport=transport)

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.client.close()

    def passage_input(self, text):
        return f"passage: {text}" if self.embed_prefix == "e5" else text

    def query_input(self, text):
        return f"query: {text}" if self.embed_prefix == "e5" else text

    def embedding_digest(self):
        return f"remote:{self.embed_model}:{self.dimension}"

    def embed(self, texts):
        if not texts:
            return []
        payload = {"model": self.embed_model, "input": list(texts), "dimensions": self.dimension}
        try:
            for attempt in range(1, 5):
                response = self.client.post(self.embeddings_url, json=payload)
                if response.status_code in (429, 503) and attempt < 4:
                    time.sleep(_retry_wait(response, attempt))
                    continue
                if response.status_code == 400 and "context" in response.text.lower():
                    raise ContextTooLong("Embedding input exceeds remote model context length")
                if response.is_error:
                    raise RuntimeError(
                        f"Embed API HTTP {response.status_code}; check --embed-url, --embed-model, and API key"
                    )
                body = response.json()
                data = body.get("data") if isinstance(body, dict) else None
                if not isinstance(data, list) or len(data) != len(texts):
                    raise RuntimeError("Embed API returned unexpected embedding count")
                ordered = sorted(data, key=lambda item: item.get("index", 0))
                return [normalized_vector(item.get("embedding"), self.dimension) for item in ordered]
        except httpx.HTTPError as error:
            raise RuntimeError(
                f"Embed API transport failure ({type(error).__name__}); check --embed-url and network"
            ) from None
        raise RuntimeError("Embed API failed after retries")
