from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from app.deps import get_current_user
from app.storage import get_storage

router = APIRouter()


@router.get("/presigned-url")
async def get_presigned_url(file_path: str, _email: str = Depends(get_current_user), storage=Depends(get_storage)):
    try:
        return {"url": storage.get_presigned_url(file_path)}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    email: str = Depends(get_current_user),
    storage=Depends(get_storage),
):
    content = await file.read()
    result = storage.upload_file(
        filename=file.filename,
        content=content,
        mimetype=file.content_type,
        folder_id=storage.user_prefix(email),
    )
    return {
        "id": result.get("id"),
        "title": file.filename,
        "filePath": result.get("filePath"),
        "webViewLink": result.get("webViewLink"),
    }
