from app.data.db import ensure_db_initialized, get_sessionmaker
from app.data.repositories import DocumentRepository
from app.domain.dtos import DocumentDTO

def test_create_and_get_document():
    ensure_db_initialized()
    repo=DocumentRepository(get_sessionmaker())
    d=repo.create_from_dto(DocumentDTO(title='Test Doc'))
    got=repo.get(d.id)
    assert got is not None and got.title=='Test Doc'
