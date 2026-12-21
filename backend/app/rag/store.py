from __future__ import annotations

import os
import time
from typing import Optional

from pinecone import Pinecone, ServerlessSpec

from app.config import require_env
from app.rag.embeddings import EMBEDDING_DIMENSION

_store: Optional["PineconeResourceStore"] = None


def namespace_for_user(email: str) -> str:
    return email.lower()


class PineconeResourceStore:
    def __init__(self, index=None) -> None:
        self.index = index if index is not None else _connect_index()

    def replace_resource_chunks(
        self,
        email: str,
        note_id: str,
        resource_id: str,
        resource_type: str,
        resource_name: str,
        chunks: list[str],
        embeddings: list[list[float]],
    ) -> None:
        namespace = namespace_for_user(email)
        self.delete_resource_vectors(email=email, resource_id=resource_id)
        vectors = []
        for chunk_index, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            vectors.append(
                {
                    "id": f"{resource_id}:{chunk_index}",
                    "values": embedding,
                    "metadata": {
                        "user_id": email,
                        "note_id": note_id,
                        "resource_id": resource_id,
                        "resource_type": resource_type,
                        "resource_name": resource_name,
                        "chunk_index": chunk_index,
                        "text": chunk,
                    },
                }
            )
        if vectors:
            self.index.upsert(vectors=vectors, namespace=namespace)

    def delete_resource_vectors(self, email: str, resource_id: str) -> None:
        try:
            self.index.delete(
                filter={"resource_id": {"$eq": resource_id}},
                namespace=namespace_for_user(email),
            )
        except Exception:
            # A namespace may not exist yet for a first-time user.
            return

    def query_resource_chunks(
        self,
        email: str,
        embedding: list[float],
        note_id: Optional[str] = None,
        resource_id: Optional[str] = None,
        top_k: int = 5,
    ):
        metadata_filter = {}
        if note_id:
            metadata_filter["note_id"] = {"$eq": note_id}
        if resource_id:
            metadata_filter["resource_id"] = {"$eq": resource_id}
        kwargs = {
            "vector": embedding,
            "namespace": namespace_for_user(email),
            "top_k": top_k,
            "include_metadata": True,
        }
        if metadata_filter:
            kwargs["filter"] = metadata_filter
        return self.index.query(**kwargs)


def _connect_index():
    api_key = require_env("PINECONE_API_KEY")
    index_name = os.getenv("PINECONE_INDEX_NAME", "notes-llm-resources")
    cloud = os.getenv("PINECONE_CLOUD", "aws")
    region = os.getenv("PINECONE_REGION", "us-east-1")
    client = Pinecone(api_key=api_key)
    if not client.has_index(index_name):
        client.create_index(
            name=index_name,
            dimension=EMBEDDING_DIMENSION,
            metric="cosine",
            spec=ServerlessSpec(cloud=cloud, region=region),
        )
        _wait_for_index(client, index_name)
    return client.index(index_name)


def _wait_for_index(client: Pinecone, index_name: str, timeout_seconds: int = 60) -> None:
    deadline = time.time() + timeout_seconds
    while time.time() < deadline:
        description = client.describe_index(index_name)
        status = getattr(description, "status", None) or {}
        ready = status.get("ready") if isinstance(status, dict) else getattr(status, "ready", False)
        if ready:
            return
        time.sleep(1)
    raise TimeoutError(f"Pinecone index {index_name} was not ready in time")


def get_store() -> PineconeResourceStore:
    global _store
    if _store is None:
        _store = PineconeResourceStore()
    return _store
