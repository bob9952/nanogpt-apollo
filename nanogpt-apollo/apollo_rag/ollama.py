"""Small Ollama client: explicit models and requests, never downloads."""

import json
import time
from urllib.parse import urlsplit

import httpx
import numpy as np

DEFAULT_URL = "http://localhost:11434"
CHAT_MODEL = "qwen3.5:4b-q4_K_M"
EMBED_MODEL = "qllama/multilingual-e5-small:q8_0"
DIMENSION = 384
EMBED_PREFIX = "e5"
EMBED_PREFIXES = ("e5", "none")
NUM_CTX = 4096
NUM_PREDICT = 256


class ContextTooLong(RuntimeError):
    pass


def normalized_vector(value, dimension=DIMENSION):
    try:
        vector = np.asarray(value, dtype=np.float32)
        if vector.shape != (dimension,) or not np.isfinite(vector).all():
            raise ValueError
        norm = float(np.linalg.norm(vector))
        if not np.isfinite(norm) or norm <= 0:
            raise ValueError
    except (ValueError, TypeError, OverflowError):
        raise RuntimeError(f"Invalid embedding; expected {dimension} finite, nonzero dimensions") from None
    return vector / norm


class Ollama:
    def __init__(self, endpoint=DEFAULT_URL, *, chat_model=CHAT_MODEL, embed_model=EMBED_MODEL,
                 dimension=DIMENSION, embed_prefix=EMBED_PREFIX, num_ctx=NUM_CTX,
                 num_predict=NUM_PREDICT, transport=None):
        try:
            url = urlsplit(endpoint)
            valid = (url.scheme in {"http", "https"} and url.hostname and url.port != 0
                     and not url.username and not url.password and not url.query
                     and not url.fragment and url.path in {"", "/"})
        except ValueError:
            valid = False
        if not valid:
            raise ValueError("Use an http(s) Ollama root URL without credentials, query, or path")
        if not isinstance(embed_model, str) or not embed_model.strip():
            raise ValueError("--embed-model must be a nonempty local Ollama model tag")
        if type(dimension) is not int or not 1 <= dimension <= 16384:
            raise ValueError("--embed-dim must be between 1 and 16384")
        if embed_prefix not in EMBED_PREFIXES:
            raise ValueError("--embed-prefix must be e5 or none")
        if type(num_ctx) is not int or not 512 <= num_ctx <= 131072:
            raise ValueError("--num-ctx must be between 512 and 131072 tokens")
        if type(num_predict) is not int or not 1 <= num_predict < num_ctx:
            raise ValueError(f"--num-predict must be between 1 and {num_ctx - 1} tokens")
        # Explicit endpoint only: never send proprietary text through an env proxy.
        self.chat_model = chat_model
        self.embed_model = embed_model
        self.dimension = dimension
        self.embed_prefix = embed_prefix
        self.num_ctx = num_ctx
        self.num_predict = num_predict
        self.client = httpx.Client(base_url=endpoint.rstrip("/"), timeout=httpx.Timeout(120, connect=3),
                                   trust_env=False, transport=transport)

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.client.close()

    def request(self, method, path, payload=None):
        try:
            response = self.client.request(method, path, json=payload)
        except httpx.HTTPError:
            raise RuntimeError("Ollama is unreachable; start Ollama and check --ollama-url") from None
        if response.is_error:
            # Inspect only to classify; never expose response bodies or HTTP errors.
            body = response.text.lower()
            if path == "/api/embed" and response.status_code in {400, 413, 422, 500} and (
                "context length" in body or "input length" in body or "too long" in body
                or response.status_code == 413
            ):
                raise ContextTooLong("Ollama rejected an embedding input length")
            raise RuntimeError("Ollama request failed; check installed models and Ollama server logs")
        try:
            result = response.json()
            if not isinstance(result, dict):
                raise ValueError
            return result
        except (ValueError, TypeError):
            raise RuntimeError("Ollama returned invalid JSON; check the server version") from None

    def models(self):
        records = self.request("GET", "/api/tags").get("models")
        if not isinstance(records, list):
            raise RuntimeError("Ollama model inventory is invalid; check the server version")
        result = {}
        for record in records:
            if not isinstance(record, dict):
                raise RuntimeError("Ollama model inventory is invalid; check the server version")
            if record.get("remote_host") or record.get("remote_model"):
                continue
            name, digest = record.get("name", record.get("model")), record.get("digest")
            if isinstance(name, str) and isinstance(digest, str) and digest:
                result[name] = digest
        return result

    def embedding_digest(self):
        digest = self.models().get(self.embed_model)
        if not digest:
            raise RuntimeError(f"Required embedding model is missing; install {self.embed_model} explicitly")
        return digest

    def passage_input(self, text):
        if not isinstance(text, str) or not text.startswith("passage: "):
            raise ValueError("Prepared passage input must start with 'passage: '")
        return text if self.embed_prefix == "e5" else text[len("passage: "):]

    def query_input(self, query):
        return f"query: {query}" if self.embed_prefix == "e5" else query

    def doctor(self):
        version = self.request("GET", "/api/version").get("version")
        if not isinstance(version, str) or not version:
            raise RuntimeError("Ollama version response is invalid; check the server version")
        models = self.models()
        required = tuple(dict.fromkeys((self.chat_model, self.embed_model)))
        missing = [name for name in required if name not in models]
        if missing:
            raise RuntimeError("Required Ollama model missing; install explicitly: " + ", ".join(missing))
        return {"version": version, "models": {name: models[name] for name in required}}

    def embed(self, texts):
        result = self.request("POST", "/api/embed", {
            "model": self.embed_model, "input": texts, "truncate": False,
        }).get("embeddings")
        if not isinstance(result, list) or len(result) != len(texts):
            raise RuntimeError("Ollama returned the wrong embedding count; check the server version")
        return [normalized_vector(value, self.dimension) for value in result]

    def generate(self, prompt, system):
        """Yield validated NDJSON records; never expose server bodies in errors."""
        payload = {
            "model": self.chat_model, "prompt": prompt, "system": system,
            "think": False, "stream": True, "keep_alive": "30m",
            "options": {"temperature": 0, "num_ctx": self.num_ctx,
                        "num_thread": 8, "num_predict": self.num_predict},
        }
        done = False
        line_number = 0
        try:
            with self.client.stream("POST", "/api/generate", json=payload,
                                    timeout=httpx.Timeout(300, connect=3)) as response:
                if response.is_error:
                    raise RuntimeError(f"Ollama generation HTTP {response.status_code}; check installed chat model and server logs")
                for line_number, line in enumerate(response.iter_lines(), 1):
                    if not line.strip():
                        continue
                    try:
                        record = json.loads(line)
                    except (ValueError, TypeError):
                        raise RuntimeError(f"Ollama generation malformed JSON at stream line {line_number}; inspect server logs") from None
                    if not isinstance(record, dict):
                        raise RuntimeError(f"Ollama generation invalid record at stream line {line_number}; expected an object")
                    if "error" in record:
                        raise RuntimeError(f"Ollama generation server error at stream line {line_number}; inspect server logs")
                    if (not isinstance(record.get("done"), bool)
                            or not isinstance(record.get("response", ""), str)):
                        raise RuntimeError(f"Ollama generation invalid fields at stream line {line_number}; inspect server version")
                    if done:
                        raise RuntimeError(f"Ollama generation record after completion at stream line {line_number}; inspect server version")
                    done = record["done"]
                    # Deliberately do not forward thinking or arbitrary server fields.
                    yield {key: record[key] for key in (
                        "response", "done", "done_reason", "load_duration", "eval_count", "eval_duration"
                    ) if key in record}
        except httpx.HTTPError as error:
            raise RuntimeError(f"Ollama generation transport failure ({type(error).__name__}) after stream line {line_number}; check endpoint and server logs") from None
        if not done:
            raise RuntimeError(f"Ollama generation incomplete after stream line {line_number}; missing done record; retry or inspect server logs")


class OpenAIChat:
    """Minimal OpenAI-compatible streaming chat client (Gemini API, Modal vLLM, OpenRouter, OpenAI)."""

    def __init__(self, endpoint, *, chat_model, api_key="", num_ctx=NUM_CTX,
                 num_predict=NUM_PREDICT, transport=None):
        try:
            url = urlsplit(endpoint)
            valid = (url.scheme in {"http", "https"} and url.hostname and url.port != 0
                     and not url.username and not url.password and not url.query and not url.fragment)
        except ValueError:
            valid = False
        if not valid:
            raise ValueError("Use an http(s) --chat-url without credentials, query, or fragment")
        if not isinstance(chat_model, str) or not chat_model.strip():
            raise ValueError("--model must be a nonempty chat model name")
        if type(num_ctx) is not int or not 512 <= num_ctx <= 131072:
            raise ValueError("--num-ctx must be between 512 and 131072 tokens")
        if type(num_predict) is not int or not 1 <= num_predict < num_ctx:
            raise ValueError(f"--num-predict must be between 1 and {num_ctx - 1} tokens")
        self.chat_model = chat_model
        self.num_ctx = num_ctx
        self.num_predict = num_predict
        base = endpoint.rstrip("/")
        self.completions_url = base if base.endswith("/chat/completions") else f"{base}/chat/completions"
        headers = {"Content-Type": "application/json"}
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"
        self.client = httpx.Client(headers=headers,
                                   timeout=httpx.Timeout(120, connect=10), transport=transport)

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
                        retry_after = response.headers.get("retry-after", "").strip()
                        try:
                            wait = min(max(float(retry_after), 1.0), 60.0)
                        except ValueError:
                            wait = 2.0 * attempt
                        time.sleep(wait)
                        continue
                    if response.is_error:
                        raise RuntimeError(
                            f"Chat API HTTP {response.status_code}; check --chat-url, --model, and APOLLO_CHAT_API_KEY / GEMINI_API_KEY"
                        )
                    for line_number, line in enumerate(response.iter_lines(), 1):
                        text_line = line.strip()
                        if not text_line or not text_line.startswith("data:"):
                            continue
                        data = text_line[len("data:"):].strip()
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
