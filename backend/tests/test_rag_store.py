from unittest.mock import MagicMock

from app.rag.store import PineconeResourceStore, namespace_for_user


def test_namespace_for_user_lowercases_email():
    assert namespace_for_user("Test@Example.COM") == "test@example.com"


def test_replace_resource_chunks_uses_user_namespace_and_metadata():
    index = MagicMock()
    store = PineconeResourceStore(index=index)
    chunks = ["alpha", "beta"]
    embeddings = [[0.1, 0.2], [0.3, 0.4]]

    store.replace_resource_chunks(
        email="User@Example.com",
        note_id="note-1",
        resource_id="res-1",
        resource_type="Note",
        resource_name="My Note",
        chunks=chunks,
        embeddings=embeddings,
    )

    index.delete.assert_called_once_with(
        filter={"resource_id": {"$eq": "res-1"}},
        namespace="user@example.com",
    )
    upsert_kwargs = index.upsert.call_args.kwargs
    assert upsert_kwargs["namespace"] == "user@example.com"
    vectors = upsert_kwargs["vectors"]
    assert vectors[0]["id"] == "res-1:0"
    assert vectors[0]["values"] == [0.1, 0.2]
    assert vectors[0]["metadata"]["user_id"] == "User@Example.com"
    assert vectors[0]["metadata"]["note_id"] == "note-1"
    assert vectors[0]["metadata"]["resource_id"] == "res-1"
    assert vectors[0]["metadata"]["resource_type"] == "Note"
    assert vectors[0]["metadata"]["resource_name"] == "My Note"
    assert vectors[0]["metadata"]["chunk_index"] == 0
    assert vectors[0]["metadata"]["text"] == "alpha"
    assert vectors[1]["id"] == "res-1:1"


def test_indexing_user_a_does_not_write_user_b_namespace():
    index = MagicMock()
    store = PineconeResourceStore(index=index)
    store.replace_resource_chunks(
        email="a@example.com",
        note_id="note-1",
        resource_id="res-1",
        resource_type="Note",
        resource_name="A",
        chunks=["hello"],
        embeddings=[[0.1]],
    )
    namespaces = {call.kwargs.get("namespace") for call in index.upsert.call_args_list}
    namespaces.update(call.kwargs.get("namespace") for call in index.delete.call_args_list)
    assert namespaces == {"a@example.com"}
    assert "b@example.com" not in namespaces


def test_delete_resource_vectors_filters_by_resource_in_user_namespace():
    index = MagicMock()
    store = PineconeResourceStore(index=index)
    store.delete_resource_vectors(email="User@Example.com", resource_id="res-9")
    index.delete.assert_called_once_with(
        filter={"resource_id": {"$eq": "res-9"}},
        namespace="user@example.com",
    )


def test_query_resource_chunks_filters_note_and_resource():
    index = MagicMock()
    index.query.return_value = {"matches": []}
    store = PineconeResourceStore(index=index)
    store.query_resource_chunks(
        email="User@Example.com",
        embedding=[0.1, 0.2],
        note_id="note-1",
        resource_id="res-1",
        top_k=3,
    )
    kwargs = index.query.call_args.kwargs
    assert kwargs["namespace"] == "user@example.com"
    assert kwargs["vector"] == [0.1, 0.2]
    assert kwargs["top_k"] == 3
    assert kwargs["include_metadata"] is True
    assert kwargs["filter"] == {
        "note_id": {"$eq": "note-1"},
        "resource_id": {"$eq": "res-1"},
    }
