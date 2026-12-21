from bson import ObjectId

from tests.conftest import VALID_RES_ID


def test_get_signed_url_not_found(client, mock_db):
    mock_db.resources.find_one.return_value = None
    response = client.get(f"/resources/{str(ObjectId())}/signed-url")
    assert response.status_code == 404


def test_get_signed_url_malformed(client):
    response = client.get("/resources/not-an-id/signed-url")
    assert response.status_code == 400
