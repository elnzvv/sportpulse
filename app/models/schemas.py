from pydantic import BaseModel
from datetime import datetime
from typing import Optional


class NewsCreate(BaseModel):
    title: str
    content: str
    source_url: Optional[str] = None
    topic: str
    published_at: Optional[datetime] = None


class NewsResponse(BaseModel):
    id: int
    title: str
    content: str
    source_url: Optional[str] = None
    topic: str
    published_at: Optional[datetime] = None
    created_at: datetime

    class Config:
        from_attributes = True