import re
import threading
import time
from typing import Callable, Optional

from google import genai
from google.genai import types

from app.config import require_env

EMBEDDING_MODEL = "gemini-embedding-001"
EMBEDDING_DIMENSION = 3072
MAX_BATCH_SIZE = 8
MAX_BATCH_TOKENS = 3000
TOKENS_PER_MINUTE = 18000
MAX_RETRIES = 10

ProgressCallback = Callable[[int, int], None]

_client_instance: genai.Client | None = None
_window_started_at = 0.0
_window_tokens = 0
_embed_lock = threading.Lock()


def _client() -> genai.Client:
    # Keep one live client. google-genai closes the HTTP session in Client.__del__,
    # so a temporary Client can be collected before embed_content sends the request.
    global _client_instance
    if _client_instance is None:
        _client_instance = genai.Client(api_key=require_env("GEMINI_API_KEY"))
    return _client_instance


def _token_estimate(text: str) -> int:
    words = len((text or "").split())
    chars = len(text or "")
    return max(1, words, (chars + 3) // 4)


def _batches(texts: list[str]) -> list[list[str]]:
    batches: list[list[str]] = []
    current: list[str] = []
    current_tokens = 0
    for text in texts:
        tokens = _token_estimate(text)
        would_exceed = current and (
            len(current) >= MAX_BATCH_SIZE or current_tokens + tokens > MAX_BATCH_TOKENS
        )
        if would_exceed:
            batches.append(current)
            current = []
            current_tokens = 0
        current.append(text)
        current_tokens += tokens
    if current:
        batches.append(current)
    return batches


def _wait_for_minute_budget(tokens: int) -> None:
    global _window_started_at, _window_tokens
    now = time.monotonic()
    if _window_started_at == 0.0 or now - _window_started_at >= 60:
        _window_started_at = now
        _window_tokens = 0
    if _window_tokens + tokens > TOKENS_PER_MINUTE:
        sleep_for = max(0.0, 60 - (now - _window_started_at)) + 1
        time.sleep(sleep_for)
        _window_started_at = time.monotonic()
        _window_tokens = 0
    _window_tokens += tokens


def _is_quota_error(exc: Exception) -> bool:
    code = getattr(exc, "code", None) or getattr(exc, "status_code", None)
    message = str(exc)
    return code == 429 or "RESOURCE_EXHAUSTED" in message or "429" in message


def _retry_delay_seconds(exc: Exception) -> float:
    message = str(exc)
    match = re.search(r"retryDelay['\"]:\s*['\"](\d+)s", message)
    if match:
        return float(match.group(1)) + 1
    match = re.search(r"retry in ([0-9.]+)s", message, flags=re.IGNORECASE)
    if match:
        return float(match.group(1)) + 1
    return 61.0


def _embed_batch(texts: list[str]) -> list[list[float]]:
    last_error: Exception | None = None
    for attempt in range(MAX_RETRIES):
        try:
            response = _client().models.embed_content(
                model=EMBEDDING_MODEL,
                contents=texts,
                config=types.EmbedContentConfig(task_type="RETRIEVAL_DOCUMENT"),
            )
            return [list(item.values) for item in response.embeddings]
        except Exception as exc:
            last_error = exc
            if not _is_quota_error(exc) or attempt == MAX_RETRIES - 1:
                raise
            time.sleep(_retry_delay_seconds(exc))
            global _window_started_at, _window_tokens
            _window_started_at = time.monotonic()
            _window_tokens = 0
    raise last_error or RuntimeError("Embedding failed")


def embed_documents(
    texts: list[str],
    on_progress: Optional[ProgressCallback] = None,
) -> list[list[float]]:
    if not texts:
        return []
    vectors: list[list[float]] = []
    done = 0
    with _embed_lock:
        for batch in _batches(texts):
            _wait_for_minute_budget(sum(_token_estimate(text) for text in batch))
            vectors.extend(_embed_batch(batch))
            done += len(batch)
            if on_progress:
                on_progress(done, len(texts))
    return vectors
