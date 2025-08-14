import uuid,datetime,os
from sqlalchemy.orm import DeclarativeBase, relationship, Mapped, mapped_column
from sqlalchemy import String, Boolean, Date, DateTime, Integer, ForeignKey, Enum as SAEnum
from ..domain.enums import Status, Priority
from ..config import FILES_DIR, THUMBS_DIR
class Base(DeclarativeBase): pass

def guid(): return uuid.uuid4().hex
class Document(Base):
    __tablename__='documents'
    id: Mapped[str]=mapped_column(String, primary_key=True, default=guid)
    title: Mapped[str]=mapped_column(String, nullable=False)
    document_number: Mapped[str|None]=mapped_column(String, nullable=True)
    document_date: Mapped[datetime.date|None]=mapped_column(Date, nullable=True)
    sender: Mapped[str|None]=mapped_column(String, nullable=True)
    recipient: Mapped[str|None]=mapped_column(String, nullable=True)
    description: Mapped[str|None]=mapped_column(String, nullable=True)
    status: Mapped[Status]=mapped_column(SAEnum(Status), default=Status.New, nullable=False)
    priority: Mapped[Priority]=mapped_column(SAEnum(Priority), default=Priority.Normal, nullable=False)
    tags_csv: Mapped[str|None]=mapped_column(String, nullable=True)
    created_at: Mapped[datetime.datetime]=mapped_column(DateTime, default=lambda: datetime.datetime.utcnow(), nullable=False)
    updated_at: Mapped[datetime.datetime]=mapped_column(DateTime, default=lambda: datetime.datetime.utcnow(), onupdate=lambda: datetime.datetime.utcnow(), nullable=False)
    added_by: Mapped[str|None]=mapped_column(String, nullable=True)
    last_edited_by: Mapped[str|None]=mapped_column(String, nullable=True)
    is_deleted: Mapped[bool]=mapped_column(Boolean, default=False)
    files: Mapped[list['DocumentFile']]=relationship(back_populates='document', cascade='all, delete-orphan')
class DocumentFile(Base):
    __tablename__='document_files'
    id: Mapped[str]=mapped_column(String, primary_key=True, default=guid)
    document_id: Mapped[str]=mapped_column(String, ForeignKey('documents.id', ondelete='CASCADE'))
    original_file_name: Mapped[str]=mapped_column(String)
    mime_type: Mapped[str]=mapped_column(String)
    extension: Mapped[str]=mapped_column(String)
    file_size_bytes: Mapped[int]=mapped_column(Integer)
    sha256: Mapped[str]=mapped_column(String)
    storage_path: Mapped[str]=mapped_column(String)
    is_primary: Mapped[bool]=mapped_column(Boolean, default=False)
    page_count: Mapped[int|None]=mapped_column(Integer, nullable=True)
    thumbnail_path: Mapped[str|None]=mapped_column(String, nullable=True)
    ocr_text: Mapped[str|None]=mapped_column(String, nullable=True)
    document: Mapped['Document']=relationship(back_populates='files')
    def absolute_path(self)->str: return str(FILES_DIR / self.storage_path)
    def thumbnail_abs_path(self):
        if not self.thumbnail_path: return None
        return str(THUMBS_DIR / self.thumbnail_path)
