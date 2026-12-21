from unittest.mock import AsyncMock, MagicMock

from bson import ObjectId

from tests.conftest import VALID_ID, VALID_RES_ID


def test_check_user_status_not_verified(client):
    response = client.get("/check-status/test@example.com")
    assert response.status_code == 200
    assert response.json() == {"verified": False}


def test_verify_user(client):
    response = client.post("/admin/verify-user", json={"email": "test@example.com"})
    assert response.status_code == 200
    assert response.json() == {"message": "User verified"}


def test_create_and_get_note(client):
    response = client.post("/notes", json={"name": "Test Note"})
    assert response.status_code == 200
    assert response.json()["id"] == VALID_ID

    response = client.get("/notes")
    assert response.status_code == 200
    assert response.json() == []


def test_update_note_name(client):
    response = client.put(f"/notes/{VALID_ID}", json={"name": "Updated Note Name"})
    assert response.status_code == 200
    assert response.json() == {"message": "Note updated"}


def test_delete_note(client):
    response = client.delete(f"/notes/{VALID_ID}")
    assert response.status_code == 204


def test_get_note_nonexistent(client, mock_db):
    mock_db.notes.find_one = AsyncMock(return_value=None)
    response = client.get(f"/notes/{VALID_ID}")
    assert response.status_code == 404


def test_get_note_malformed(client):
    response = client.get("/notes/invalid-id")
    assert response.status_code == 400


def test_update_note_name_nonexistent(client, mock_db):
    mock_db.notes.update_one = AsyncMock(return_value=MagicMock(modified_count=0))
    response = client.put(f"/notes/{VALID_ID}", json={"name": "New Name"})
    assert response.status_code == 404


def test_delete_note_nonexistent(client, mock_db):
    mock_db.notes.delete_one = AsyncMock(return_value=MagicMock(deleted_count=0))
    response = client.delete(f"/notes/{VALID_ID}")
    assert response.status_code == 404


def test_create_resource(client):
    response = client.post(
        "/resources",
        json={
            "noteId": VALID_ID,
            "type": "text",
            "name": "Resource Name",
            "content": "Resource Content",
        },
    )
    assert response.status_code == 200
    assert response.json()["id"] == VALID_RES_ID


def test_create_document_resource_stores_b2_object_key(client, mock_db):
    response = client.post(
        "/resources",
        json={
            "noteId": VALID_ID,
            "type": "Document",
            "name": "Devkibai.pdf",
            "content": "https://f003.backblazeb2.com/file/notes-llm/ms.aaabb@gmail.com/Devkibai.pdf",
        },
    )
    assert response.status_code == 200
    stored = mock_db.resources.insert_one.call_args[0][0]
    assert stored["content"] == "ms.aaabb@gmail.com/Devkibai.pdf"


def test_update_resource(client):
    response = client.patch(f"/resources/{VALID_RES_ID}", json={"name": "New Name"})
    assert response.status_code == 200
    assert response.json() == {"message": "Resource updated"}


def test_delete_resource(client, mock_db):
    mock_db.resources.delete_one = AsyncMock(return_value=MagicMock(deleted_count=1))
    response = client.delete(f"/resources/{VALID_RES_ID}")
    assert response.status_code == 204


def test_delete_resource_malformed(client):
    response = client.delete("/resources/invalid-id")
    assert response.status_code == 400


def test_delete_resource_nonexistent(client, mock_db):
    mock_db.resources.delete_one = AsyncMock(return_value=MagicMock(deleted_count=0))
    response = client.delete(f"/resources/{VALID_RES_ID}")
    assert response.status_code == 404


def test_signed_url_for_document(client, mock_db, mock_storage):
    mock_db.resources.find_one = AsyncMock(
        return_value={
            "_id": ObjectId(VALID_RES_ID),
            "email": "test@example.com",
            "content": "https://f003.backblazeb2.com/file/notes-llm/ms.aaabb@gmail.com/Devkibai.pdf",
        }
    )
    response = client.get(f"/resources/{VALID_RES_ID}/signed-url")
    assert response.status_code == 200
    assert response.json() == {"url": "https://signed.example/file.pdf"}
    mock_storage.get_presigned_url.assert_called_once()
