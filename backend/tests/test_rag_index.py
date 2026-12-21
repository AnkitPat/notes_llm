import asyncio
from unittest.mock import AsyncMock, MagicMock

from bson import ObjectId

from app.rag.index import delete_resource_vectors, index_resource


NOTE_ID = ObjectId("507f1f77bcf86cd799439011")
RESOURCE_ID = ObjectId("507f1f77bcf86cd799439012")


def test_index_resource_embeds_chunks_and_sets_embedded_true():
    db = MagicMock()
    db.resources.find_one = AsyncMock(
        return_value={
            "_id": RESOURCE_ID,
            "noteId": NOTE_ID,
            "type": "Note",
            "name": "My Note",
            "content": "<p>Indexed body</p>",
            "email": "test@example.com",
            "embedded": False,
        }
    )
    db.resources.update_one = AsyncMock()
    store = MagicMock()
    embedder = MagicMock(return_value=[[0.1, 0.2]])

    asyncio.run(
        index_resource(
            resource_id=str(RESOURCE_ID),
            email="test@example.com",
            db=db,
            store=store,
            embedder=embedder,
        )
    )

    embedder.assert_called_once()
    store.replace_resource_chunks.assert_called_once()
    kwargs = store.replace_resource_chunks.call_args.kwargs
    assert kwargs["email"] == "test@example.com"
    assert kwargs["note_id"] == str(NOTE_ID)
    assert kwargs["resource_id"] == str(RESOURCE_ID)
    assert kwargs["chunks"] == ["Indexed body"]
    db.resources.update_one.assert_awaited()
    updates = [call[0][1]["$set"] for call in db.resources.update_one.call_args_list]
    assert {"embedded": True, "embeddingStatus": "ready", "embeddingProgress": 100} in updates


def test_index_resource_leaves_embedded_false_on_failure():
    db = MagicMock()
    db.resources.find_one = AsyncMock(
        return_value={
            "_id": RESOURCE_ID,
            "noteId": NOTE_ID,
            "type": "Note",
            "name": "My Note",
            "content": "<p>Indexed body</p>",
            "email": "test@example.com",
        }
    )
    db.resources.update_one = AsyncMock()
    store = MagicMock()
    store.replace_resource_chunks.side_effect = RuntimeError("pinecone down")
    embedder = MagicMock(return_value=[[0.1, 0.2]])

    asyncio.run(
        index_resource(
            resource_id=str(RESOURCE_ID),
            email="test@example.com",
            db=db,
            store=store,
            embedder=embedder,
        )
    )

    updates = [call[0][1]["$set"] for call in db.resources.update_one.call_args_list]
    assert any(item.get("embeddingStatus") == "failed" and item.get("embedded") is False for item in updates)


def test_delete_resource_vectors_uses_store():
    store = MagicMock()
    asyncio.run(delete_resource_vectors("res-1", "test@example.com", store=store))
    store.delete_resource_vectors.assert_called_once_with(
        email="test@example.com",
        resource_id="res-1",
    )
