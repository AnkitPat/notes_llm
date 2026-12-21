from unittest.mock import MagicMock

from app.storage.b2 import BackblazeB2Helper


def test_download_file_returns_object_bytes():
    helper = BackblazeB2Helper.__new__(BackblazeB2Helper)
    downloaded = MagicMock()

    def save(buffer):
        buffer.write(b"pdf-bytes")

    downloaded.save.side_effect = save
    helper.bucket = MagicMock()
    helper.bucket.download_file_by_name.return_value = downloaded

    assert helper.download_file("user@example.com/doc.pdf") == b"pdf-bytes"
    helper.bucket.download_file_by_name.assert_called_once_with("user@example.com/doc.pdf")
