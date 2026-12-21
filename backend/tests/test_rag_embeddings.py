from unittest.mock import MagicMock, patch

from app.rag.embeddings import _client, embed_documents


def test_gemini_client_is_reused():
    first = MagicMock(name="client-1")
    second = MagicMock(name="client-2")
    with patch("app.rag.embeddings._client_instance", None):
        with patch("app.rag.embeddings.genai.Client", side_effect=[first, second]) as ctor:
            with patch("app.rag.embeddings.require_env", return_value="test-key"):
                assert _client() is first
                assert _client() is first
        ctor.assert_called_once()


def test_embed_documents_returns_vectors_from_gemini():
    embedding = MagicMock()
    embedding.values = [0.1, 0.2, 0.3]
    response = MagicMock()
    response.embeddings = [embedding]
    client = MagicMock()
    client.models.embed_content.return_value = response

    with patch("app.rag.embeddings._client", return_value=client):
        vectors = embed_documents(["hello"])

    assert vectors == [[0.1, 0.2, 0.3]]
    kwargs = client.models.embed_content.call_args.kwargs
    assert kwargs["model"] == "gemini-embedding-001"
    assert kwargs["contents"] == ["hello"]


def _embedding_response(values: list[float]):
    embedding = MagicMock()
    embedding.values = values
    response = MagicMock()
    response.embeddings = [embedding]
    return response


def test_embed_documents_splits_large_inputs_into_sequential_batches():
    texts = [f"word{i} " * 500 for i in range(20)]
    client = MagicMock()

    def fake_embed(**kwargs):
        contents = kwargs["contents"]
        return MagicMock(
            embeddings=[MagicMock(values=[float(index)]) for index, _ in enumerate(contents)]
        )

    client.models.embed_content.side_effect = fake_embed

    with patch("app.rag.embeddings._client", return_value=client):
        with patch("app.rag.embeddings.time.sleep"):
            with patch("app.rag.embeddings._window_started_at", 0.0):
                with patch("app.rag.embeddings._window_tokens", 0):
                    vectors = embed_documents(texts)

    assert client.models.embed_content.call_count >= 2
    assert len(vectors) == 20
    sent = []
    for call in client.models.embed_content.call_args_list:
        sent.extend(call.kwargs["contents"])
    assert sent == texts


def test_token_estimate_is_conservative_for_long_text():
    from app.rag.embeddings import _token_estimate

    text = "a" * 400
    assert _token_estimate(text) >= 100


def test_embed_documents_reports_progress():
    client = MagicMock()
    client.models.embed_content.return_value = _embedding_response([0.1, 0.2])
    seen = []

    with patch("app.rag.embeddings._client", return_value=client):
        embed_documents(["hello"], on_progress=lambda done, total: seen.append((done, total)))

    assert seen[-1] == (1, 1)


def test_embed_documents_retries_after_quota_error():
    client = MagicMock()
    quota_error = Exception("429 RESOURCE_EXHAUSTED Please retry in 2s")
    quota_error.code = 429
    client.models.embed_content.side_effect = [
        quota_error,
        _embedding_response([0.4, 0.5]),
    ]

    with patch("app.rag.embeddings._client", return_value=client):
        with patch("app.rag.embeddings.time.sleep") as sleeper:
            vectors = embed_documents(["hello"])

    assert vectors == [[0.4, 0.5]]
    assert client.models.embed_content.call_count == 2
    sleeper.assert_called()
