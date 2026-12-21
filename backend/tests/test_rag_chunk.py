from app.rag.chunk import chunk_text


def test_short_text_is_single_chunk():
    assert chunk_text("short note") == ["short note"]


def test_empty_text_returns_no_chunks():
    assert chunk_text("") == []
    assert chunk_text("   ") == []


def test_long_text_splits_into_multiple_chunks():
    words = [f"word{i}" for i in range(1200)]
    chunks = chunk_text(" ".join(words))
    assert len(chunks) > 1
    assert all(chunk.strip() for chunk in chunks)
    rebuilt = " ".join(chunks)
    assert "word0" in rebuilt
    assert "word1199" in rebuilt
