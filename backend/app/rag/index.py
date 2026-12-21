from __future__ import annotations

import asyncio
import logging
from typing import Callable, Optional

from bson import ObjectId

from app.rag.chunk import chunk_text
from app.rag.embeddings import embed_documents
from app.rag.extract import extract_resource_text
from app.rag.store import get_store

logger = logging.getLogger(__name__)

Embedder = Callable[..., list[list[float]]]


async def _set_index_state(db, resource_id, email: str, **fields) -> None:
    await db.resources.update_one(
        {"_id": resource_id, "email": email},
        {"$set": fields},
    )


async def index_resource(
    resource_id: str,
    email: str,
    db,
    storage=None,
    store=None,
    embedder: Optional[Embedder] = None,
    fetch_html=None,
) -> None:
    resource = await db.resources.find_one({"_id": ObjectId(resource_id), "email": email})
    if not resource:
        return

    vector_store = store or get_store()
    try:
        await _set_index_state(
            db,
            resource["_id"],
            email,
            embedded=False,
            embeddingStatus="processing",
            embeddingProgress=5,
        )
        text = extract_resource_text(resource, storage=storage, fetch_html=fetch_html)
        if not text.strip():
            text = resource.get("name") or resource_id
        chunks = chunk_text(text)
        if not chunks:
            raise RuntimeError("No text available to embed")

        loop = asyncio.get_running_loop()

        def on_progress(done: int, total: int) -> None:
            percent = 10 + int(80 * done / total) if total else 90
            future = asyncio.run_coroutine_threadsafe(
                _set_index_state(
                    db,
                    resource["_id"],
                    email,
                    embeddingStatus="processing",
                    embeddingProgress=percent,
                ),
                loop,
            )
            future.result()

        await _set_index_state(
            db,
            resource["_id"],
            email,
            embeddingStatus="processing",
            embeddingProgress=10,
        )
        if embedder is None:
            embeddings = await asyncio.to_thread(embed_documents, chunks, on_progress)
        else:
            embeddings = embedder(chunks)
            await _set_index_state(
                db,
                resource["_id"],
                email,
                embeddingStatus="processing",
                embeddingProgress=90,
            )
        await _replace_chunks(vector_store, resource, email, resource_id, chunks, embeddings)
        await _set_index_state(
            db,
            resource["_id"],
            email,
            embedded=True,
            embeddingStatus="ready",
            embeddingProgress=100,
        )
    except Exception:
        logger.exception("Failed to index resource %s", resource_id)
        await _set_index_state(
            db,
            resource["_id"],
            email,
            embedded=False,
            embeddingStatus="failed",
        )


async def _replace_chunks(vector_store, resource, email, resource_id, chunks, embeddings) -> None:
    vector_store.replace_resource_chunks(
        email=email,
        note_id=str(resource["noteId"]),
        resource_id=resource_id,
        resource_type=resource.get("type") or "",
        resource_name=resource.get("name") or "",
        chunks=chunks,
        embeddings=embeddings,
    )


async def delete_resource_vectors(resource_id: str, email: str, store=None) -> None:
    vector_store = store or get_store()
    vector_store.delete_resource_vectors(email=email, resource_id=resource_id)


async def run_index_resource(resource_id: str, email: str) -> None:
    from app.db import get_db
    from app.storage import get_storage

    storage = None
    try:
        storage = get_storage()
    except Exception:
        storage = None
    await index_resource(resource_id, email, db=get_db(), storage=storage)


async def run_delete_resource_vectors(resource_id: str, email: str) -> None:
    try:
        await delete_resource_vectors(resource_id, email)
    except Exception:
        logger.exception("Failed to delete vectors for resource %s", resource_id)
