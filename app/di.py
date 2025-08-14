from dataclasses import dataclass
from .data.db import get_sessionmaker, ensure_db_initialized
from .services.file_storage_service import FileStorageService
from .services.search_service import SearchService
from .services.print_service import PrintService
from .services.export_service import ExportService
from .services.scanning_service import ScanningService
from .services.ocr_service import OcrService
from .services.audit_service import AuditService

@dataclass
class Container:
    file_storage: FileStorageService
    search: SearchService
    print: PrintService
    export: ExportService
    scan: ScanningService
    ocr: OcrService
    audit: AuditService

def build_container()->Container:
    SessionLocal=get_sessionmaker()
    ensure_db_initialized()
    return Container(FileStorageService(), SearchService(SessionLocal), PrintService(), ExportService(), ScanningService(), OcrService(), AuditService())
