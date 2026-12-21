from unittest.mock import AsyncMock, MagicMock

from tests.conftest import VALID_ID, VALID_RES_ID


def test_create_resource_schedules_indexing(client, mock_index_jobs):
    response = client.post(
        "/resources",
        json={
            "noteId": VALID_ID,
            "type": "Note",
            "name": "Resource Name",
            "content": "Resource Content",
        },
    )
    assert response.status_code == 200
    mock_index_jobs["index"].assert_called_once_with(VALID_RES_ID, "test@example.com")


def test_update_resource_schedules_reindexing(client, mock_index_jobs):
    response = client.patch(f"/resources/{VALID_RES_ID}", json={"name": "New Name"})
    assert response.status_code == 200
    mock_index_jobs["index"].assert_called_once_with(VALID_RES_ID, "test@example.com")


def test_delete_resource_removes_vectors(client, mock_db, mock_index_jobs):
    mock_db.resources.delete_one = AsyncMock(return_value=MagicMock(deleted_count=1))
    response = client.delete(f"/resources/{VALID_RES_ID}")
    assert response.status_code == 204
    mock_index_jobs["delete"].assert_called_once_with(VALID_RES_ID, "test@example.com")
