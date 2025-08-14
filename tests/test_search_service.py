from app.data.db import ensure_db_initialized, get_sessionmaker
from app.data.repositories import DocumentRepository
from app.services.search_service import SearchService
from app.domain.dtos import DocumentDTO

def test_search_simple():
    ensure_db_initialized(); repo=DocumentRepository(get_sessionmaker()); s=SearchService(get_sessionmaker())
    d=repo.create_from_dto(DocumentDTO(title='Alpha Bravo Charlie', sender='Acme')); s.refresh_fts_for_document(d.id)
    rows=s.search_documents({'q':'alpha'}); assert any(r['Id']==d.id for r in rows)
