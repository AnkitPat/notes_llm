from typing import Optional

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException
from pydantic import BaseModel

from app.db import get_db
from app.deps import get_current_user
from app.ids import parse_object_id
from app.rag.index import run_delete_resource_vectors, run_index_resource
from app.storage import b2_file_name_from_stored_content, get_storage

router = APIRouter()


class ResourceCreate(BaseModel):
    noteId: str
    type: str
    name: str
    link: Optional[str] = None
    content: Optional[str] = None


class ResourceUpdate(BaseModel):
    name: Optional[str] = None
    content: Optional[str] = None
    link: Optional[str] = None
    embedded: Optional[bool] = None


def _serialize_resource(resource: dict) -> dict:
    resource["_id"] = str(resource["_id"])
    resource["noteId"] = str(resource["noteId"])
    return resource


@router.get("/notes/{note_id}/resources")
async def get_resources(note_id: str, email: str = Depends(get_current_user), db=Depends(get_db)):
    resources = await db.resources.find(
        {"noteId": parse_object_id(note_id), "email": email}
    ).to_list(length=100)
    return [_serialize_resource(item) for item in resources]


@router.get("/resources/{resource_id}/signed-url")
async def get_resource_signed_url(
    resource_id: str,
    email: str = Depends(get_current_user),
    db=Depends(get_db),
    storage=Depends(get_storage),
):
    resource = await db.resources.find_one({"_id": parse_object_id(resource_id), "email": email})
    if not resource:
        raise HTTPException(status_code=404, detail="Resource not found")
    file_path = resource.get("content")
    if not file_path:
        raise HTTPException(status_code=400, detail="Resource has no content path")
    return {"url": storage.get_presigned_url(file_path)}


@router.post("/resources")
async def create_resource(
    res: ResourceCreate,
    background_tasks: BackgroundTasks,
    email: str = Depends(get_current_user),
    db=Depends(get_db),
):
    content = res.content
    if res.type in ("PDF", "Document") and content:
        content = b2_file_name_from_stored_content(content)
    result = await db.resources.insert_one(
        {
            "noteId": parse_object_id(res.noteId),
            "type": res.type,
            "name": res.name,
            "link": res.link,
            "content": content,
            "embedded": False,
            "embeddingStatus": "processing",
            "embeddingProgress": 0,
            "email": email,
        }
    )
    resource_id = str(result.inserted_id)
    background_tasks.add_task(run_index_resource, resource_id, email)
    return {"id": resource_id}


@router.patch("/resources/{resource_id}")
async def update_resource(
    resource_id: str,
    res: ResourceUpdate,
    background_tasks: BackgroundTasks,
    email: str = Depends(get_current_user),
    db=Depends(get_db),
):
    update_data = {key: value for key, value in res.model_dump().items() if value is not None}
    if update_data:
        update_data["embedded"] = False
        update_data["embeddingStatus"] = "processing"
        update_data["embeddingProgress"] = 0
    await db.resources.update_one(
        {"_id": parse_object_id(resource_id), "email": email},
        {"$set": update_data},
    )
    background_tasks.add_task(run_index_resource, resource_id, email)
    return {"message": "Resource updated"}


@router.delete("/resources/{resource_id}", status_code=204)
async def delete_resource(
    resource_id: str,
    background_tasks: BackgroundTasks,
    email: str = Depends(get_current_user),
    db=Depends(get_db),
):
    result = await db.resources.delete_one({"_id": parse_object_id(resource_id), "email": email})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Resource not found")
    background_tasks.add_task(run_delete_resource_vectors, resource_id, email)
    return None
