TARGET_TOKENS = 500
MAX_TOKENS = 800
OVERLAP_TOKENS = 50


def chunk_text(text: str) -> list[str]:
    words = (text or "").split()
    if not words:
        return []
    if len(words) <= MAX_TOKENS:
        return [" ".join(words)]

    chunks: list[str] = []
    start = 0
    while start < len(words):
        end = min(start + TARGET_TOKENS, len(words))
        chunks.append(" ".join(words[start:end]))
        if end >= len(words):
            break
        start = max(end - OVERLAP_TOKENS, start + 1)
    return chunks
