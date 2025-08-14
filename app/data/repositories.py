from typing import Optional
from .db import get_sessionmaker
from .models import Document, DocumentFile
from ..domain.dtos import DocumentDTO
from ..domain.enums import Status, Priority
class DocumentRepository:
    def __init__(self, SessionLocal=None): self.SessionLocal = SessionLocal or get_sessionmaker()
    def create_from_dto(self, dto: DocumentDTO)->Document:
        with self.SessionLocal() as s:
            d=Document(title=dto.title, document_number=dto.document_number, document_date=dto.document_date, sender=dto.sender, recipient=dto.recipient, description=dto.description, status=Status[dto.status], priority=Priority[dto.priority], tags_csv=(dto.tags_csv or '').lower())
            s.add(d); s.commit(); s.refresh(d); return d
    def update_from_dto(self, dto: DocumentDTO)->Document:
        with self.SessionLocal() as s:
            d=s.get(Document, dto.id)
            if not d: raise ValueError('Document not found')
            d.title=dto.title; d.document_number=dto.document_number; d.document_date=dto.document_date; d.sender=dto.sender; d.recipient=dto.recipient; d.description=dto.description; d.status=Status[dto.status]; d.priority=Priority[dto.priority]; d.tags_csv=(dto.tags_csv or '').lower(); s.commit(); s.refresh(d); return d
    def add_file(self, **kw)->DocumentFile:
        with self.SessionLocal() as s:
            f=DocumentFile(**kw); s.add(f); s.commit(); s.refresh(f); return f
    def set_file_primary(self, file_id:str, is_primary:bool):
        with self.SessionLocal() as s:
            f=s.get(DocumentFile, file_id)
            if not f: return
            s.query(DocumentFile).filter(DocumentFile.document_id==f.document_id).update({"is_primary": False})
            f.is_primary=is_primary; s.commit()
    def get(self, id:str)->Optional[Document]:
        with self.SessionLocal() as s:
            d=s.get(Document, id)
            if not d: return None
            d.files
            return d
    def get_file(self, id:str)->Optional[DocumentFile]:
        with self.SessionLocal() as s:
            return s.get(DocumentFile, id)
    def soft_delete(self, id:str):
        with self.SessionLocal() as s:
            d=s.get(Document, id)
            if not d: return
            d.is_deleted=True; s.commit()
