from fastapi import APIRouter, HTTPException, Depends
from utils.db import db
from utils.backblaze_b2 import BackblazeB2Helper
from bson import ObjectId
from bson.errors import InvalidId
from pydantic import BaseModel
from typing import Optional
from routes.auth_deps import get_current_user

router = APIRouter()
b2_helper = BackblazeB2Helper()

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

@router.get("/notes/{note_id}/resources")
async def get_resources(note_id: str, email: str = Depends(get_current_user)):
    # Filter resources by noteId AND the user's email
    cursor = db.resources.find({
        "noteId": ObjectId(note_id),
        "email": email
    })
    resources = await cursor.to_list(length=100)
    for r in resources: 
        r["_id"] = str(r["_id"])
        r["noteId"] = str(r["noteId"])
    return resources

@router.get("/resources/{resource_id}/signed-url")
async def get_resource_signed_url(resource_id: str, email: str = Depends(get_current_user)):
    try:
        oid = ObjectId(resource_id)
    except InvalidId:
        raise HTTPException(status_code=400, detail="Invalid resource ID format")
        
    resource = await db.resources.find_one({"_id": oid, "email": email})
    if not resource:
        raise HTTPException(status_code=404, detail="Resource not found")
    
    file_path = resource.get('content')
    if not file_path:
        raise HTTPException(status_code=400, detail="Resource has no content path")
    
    signed_url = b2_helper.get_presigned_url(file_path)
    return {"url": signed_url}

@router.post("/resources")
async def create_resource(res: ResourceCreate, email: str = Depends(get_current_user)):
    content = res.content
    if res.type == 'PDF' and content:
        if content.startswith('http'):
            parts = content.split('/file/')
            if len(parts) > 1:
                bucket_path = parts[1].split('/', 1)
                if len(bucket_path) > 1:
                    content = bucket_path[1]
    
    new_res = {
        "noteId": ObjectId(res.noteId),
        "type": res.type,
        "name": res.name,
        "link": res.link,
        "content": content,
        "embedded": False,
        "email": email  # Add user email here
    }
    result = await db.resources.insert_one(new_res)
    return {"id": str(result.inserted_id)}

@router.patch("/resources/{resource_id}")
async def update_resource(resource_id: str, res: ResourceUpdate, email: str = Depends(get_current_user)):
    update_data = {k: v for k, v in res.model_dump().items() if v is not None}
    await db.resources.update_one(
        {"_id": ObjectId(resource_id), "email": email},
        {"$set": update_data}
    )
    return {"message": "Resource updated"}

@router.delete("/resources/{resource_id}", status_code=204)
async def delete_resource(resource_id: str, email: str = Depends(get_current_user)):
    try:
        oid = ObjectId(resource_id)
    except InvalidId:
        raise HTTPException(status_code=400, detail="Invalid resource ID format")
    result = await db.resources.delete_one({"_id": oid, "email": email})
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Resource not found")
    return None
