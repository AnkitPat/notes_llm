from fastapi import APIRouter, Depends, HTTPException, Response, status
from pydantic import BaseModel

from app.db import get_db
from app.deps import get_current_user
from app.ids import parse_object_id

router = APIRouter()


class NoteCreate(BaseModel):
    name: str


class NoteUpdate(BaseModel):
    resourceIds: list[str]


class NoteUpdateName(BaseModel):
    name: str


@router.get("/notes/{note_id}")
async def get_note(note_id: str, email: str = Depends(get_current_user), db=Depends(get_db)):
    obj_id = parse_object_id(note_id)
    note = await db.notes.find_one({"_id": obj_id, "userId": email})
    if not note:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")
    note["_id"] = str(note["_id"])
    return note


@router.get("/notes")
async def get_notes(email: str = Depends(get_current_user), db=Depends(get_db)):
    notes = await db.notes.find({"userId": email}).to_list(length=100)
    for note in notes:
        note["_id"] = str(note["_id"])
    return notes


@router.post("/notes")
async def create_note(note: NoteCreate, email: str = Depends(get_current_user), db=Depends(get_db)):
    result = await db.notes.insert_one({"userId": email, "name": note.name, "resourceIds": []})
    return {"id": str(result.inserted_id)}


@router.put("/notes/{note_id}")
async def update_note_name(
    note_id: str,
    note_update: NoteUpdateName,
    email: str = Depends(get_current_user),
    db=Depends(get_db),
):
    obj_id = parse_object_id(note_id)
    result = await db.notes.update_one(
        {"_id": obj_id, "userId": email},
        {"$set": {"name": note_update.name}},
    )
    if result.modified_count == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found or no change")
    return {"message": "Note updated"}


@router.patch("/notes/{note_id}")
async def update_note(
    note_id: str,
    note_update: NoteUpdate,
    email: str = Depends(get_current_user),
    db=Depends(get_db),
):
    obj_id = parse_object_id(note_id)
    resource_ids = [parse_object_id(rid) for rid in note_update.resourceIds]
    result = await db.notes.update_one(
        {"_id": obj_id, "userId": email},
        {"$set": {"resourceIds": resource_ids}},
    )
    if result.matched_count == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")
    return {"message": "Note updated"}


@router.delete("/notes/{note_id}")
async def delete_note(note_id: str, email: str = Depends(get_current_user), db=Depends(get_db)):
    obj_id = parse_object_id(note_id)
    result = await db.notes.delete_one({"_id": obj_id, "userId": email})
    if result.deleted_count == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
