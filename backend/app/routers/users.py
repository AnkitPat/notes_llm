from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.db import get_db

router = APIRouter()


class UserVerify(BaseModel):
    email: str


@router.get("/check-status/{email}")
async def check_status(email: str, db=Depends(get_db)):
    user = await db.users.find_one({"email": email})
    if not user:
        return {"verified": False}
    return {"verified": user.get("isVerified", False)}


@router.post("/admin/verify-user")
async def verify_user(user: UserVerify, db=Depends(get_db)):
    await db.users.update_one(
        {"email": user.email},
        {"$set": {"isVerified": True}},
        upsert=True,
    )
    return {"message": "User verified"}
