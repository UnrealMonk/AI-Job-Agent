from typing import Optional
from pydantic import BaseModel, HttpUrl
from datetime import datetime

class JobSearchQuery(BaseModel):
    title: str
    location: Optional[str] = None

class JobListing(BaseModel):
    title: str
    company: str
    location: str
    url: HttpUrl
    platform: str
    posted_date: Optional[str] = None
    description_snippet: Optional[str] = None
