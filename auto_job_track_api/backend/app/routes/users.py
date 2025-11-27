from fastapi import APIRouter, Depends, HTTPException
from ..models.user import User

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/")
async def list_users():
    return {"users": []}
