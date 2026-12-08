import os
from urllib.parse import quote, unquote
from b2sdk.v2 import B2Api, InMemoryAccountInfo


def b2_file_name_from_stored_content(content: str) -> str:
    """Turn a stored B2 friendly URL into the object key, or return the key as-is."""
    if not content:
        return content
    if not content.startswith("http"):
        return content
    _, _, after_file = content.partition("/file/")
    if not after_file:
        return content
    _bucket, _, object_key = after_file.partition("/")
    object_key = object_key.split("?", 1)[0]
    return unquote(object_key) if object_key else content


class BackblazeB2Helper:
    def __init__(self):
        self.application_key_id = os.getenv('B2_APPLICATION_KEY_ID')
        self.application_key = os.getenv('B2_APPLICATION_KEY')
        self.bucket_name = os.getenv('B2_BUCKET_NAME')
        
        if not self.application_key_id or not self.application_key or not self.bucket_name:
            raise Exception("Backblaze B2 credentials not fully configured")

        self.info = InMemoryAccountInfo()
        self.b2_api = B2Api(self.info)
        self.b2_api.authorize_account("production", self.application_key_id, self.application_key)
        self.bucket = self.b2_api.get_bucket_by_name(self.bucket_name)

    def get_or_create_user_folder(self, email: str) -> str:
        # B2 uses flat file system structure. Folders are just file path prefixes.
        # Returning folder-like prefix for file organization.
        return f"{email}/"

    def get_presigned_url(self, file_path: str, duration_seconds: int = 3600) -> str:
        file_name = b2_file_name_from_stored_content(file_path)
        download_auth_token = self.bucket.get_download_authorization(
            file_name_prefix=file_name,
            valid_duration_in_seconds=duration_seconds
        )
        base_url = self.b2_api.account_info.get_download_url()
        encoded_name = quote(file_name, safe="/")
        return f"{base_url}/file/{self.bucket_name}/{encoded_name}?Authorization={download_auth_token}"

    def upload_file(self, filename: str, content: bytes, mimetype: str, folder_id: str):
        # folder_id acts as file path prefix in B2
        file_path = f"{folder_id}{filename}"
        
        # B2 upload_bytes expects a file name and content
        file_version = self.bucket.upload_bytes(
            data_bytes=content,
            file_name=file_path,
            content_type=mimetype
        )
        
        # B2 doesn't return webViewLink directly like Drive.
        # Constructing a simulated response for compatibility.
        download_url = self.b2_api.account_info.get_download_url()
        encoded_path = quote(file_path, safe="/")
        return {
            "id": file_version.id_,
            "filePath": file_path,
            "webViewLink": f"{download_url}/file/{self.bucket_name}/{encoded_path}",
        }
