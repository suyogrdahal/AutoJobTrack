from pydantic import BaseModel
from typing import Optional

class Application(BaseModel):
    id: Optional[str]
    company: str
    position: str
    status: Optional[str] = 'applied'
    applied_date: Optional[str]
    source_email_id: Optional[str]
