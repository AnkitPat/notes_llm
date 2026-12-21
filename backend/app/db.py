from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app.config import require_env

_client: AsyncIOMotorClient | None = None


def get_db() -> AsyncIOMotorDatabase:
    global _client
    if _client is None:
        _client = AsyncIOMotorClient(require_env("MONGODB_URI"))
    return _client["notes_llm"]
