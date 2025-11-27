from pydantic import BaseModel, EmailStr
from typing import Optional


class User(BaseModel):
    id: Optional[str]
    email: EmailStr
    name: Optional[str]
    google_id: Optional[str]
