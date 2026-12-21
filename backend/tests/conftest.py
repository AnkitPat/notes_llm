from unittest.mock import AsyncMock, MagicMock

import pytest
from fastapi.testclient import TestClient

from app.db import get_db
from app.deps import get_current_user
from app.main import app
from app.storage import get_storage

VALID_ID = "507f1f77bcf86cd799439011"
VALID_RES_ID = "507f1f77bcf86cd799439012"


@pytest.fixture
def mock_db():
    database = MagicMock()
    database.users.find_one = AsyncMock(return_value=None)
    database.users.update_one = AsyncMock(return_value=MagicMock())
    database.notes.insert_one = AsyncMock(return_value=MagicMock(inserted_id=VALID_ID))
    database.notes.update_one = AsyncMock(return_value=MagicMock(modified_count=1, matched_count=1))
    database.notes.delete_one = AsyncMock(return_value=MagicMock(deleted_count=1))
    database.notes.find_one = AsyncMock(return_value=None)
    notes_cursor = MagicMock()
    notes_cursor.to_list = AsyncMock(return_value=[])
    database.notes.find.return_value = notes_cursor
    database.resources.insert_one = AsyncMock(return_value=MagicMock(inserted_id=VALID_RES_ID))
    database.resources.update_one = AsyncMock(return_value=MagicMock())
    database.resources.find_one = AsyncMock(return_value=None)
    database.resources.delete_one = AsyncMock(return_value=MagicMock(deleted_count=1))
    resources_cursor = MagicMock()
    resources_cursor.to_list = AsyncMock(return_value=[])
    database.resources.find.return_value = resources_cursor
    return database


@pytest.fixture
def mock_storage():
    storage = MagicMock()
    storage.get_presigned_url.return_value = "https://signed.example/file.pdf"
    storage.user_prefix.return_value = "test@example.com/"
    storage.upload_file.return_value = {
        "id": "file-id",
        "filePath": "test@example.com/doc.pdf",
        "webViewLink": "https://b2.example/file/bucket/test@example.com/doc.pdf",
    }
    storage.download_file.return_value = b"document text"
    return storage


@pytest.fixture
def mock_index_jobs(monkeypatch):
    index = AsyncMock()
    delete = AsyncMock()
    monkeypatch.setattr("app.routers.resources.run_index_resource", index)
    monkeypatch.setattr("app.routers.resources.run_delete_resource_vectors", delete)
    return {"index": index, "delete": delete}


@pytest.fixture
def client(mock_db, mock_storage, mock_index_jobs):
    app.dependency_overrides[get_current_user] = lambda: "test@example.com"
    app.dependency_overrides[get_db] = lambda: mock_db
    app.dependency_overrides[get_storage] = lambda: mock_storage
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
