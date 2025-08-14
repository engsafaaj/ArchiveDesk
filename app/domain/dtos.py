from pydantic import BaseModel, field_validator
from typing import Optional
from datetime import date
class DocumentDTO(BaseModel):
    id: Optional[str]=None
    title: str
    document_number: Optional[str]=None
    document_date: Optional[date]=None
    sender: Optional[str]=None
    recipient: Optional[str]=None
    description: Optional[str]=None
    status: str='New'
    priority: str='Normal'
    tags_csv: Optional[str]=None
    @field_validator('title')
    @classmethod
    def title_required(cls,v):
        if not v or not v.strip(): raise ValueError('Title is required.')
        return v.strip()
