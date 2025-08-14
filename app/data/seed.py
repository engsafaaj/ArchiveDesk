import random,datetime
from .db import get_sessionmaker, ensure_db_initialized
from .models import Document
from ..domain.enums import Status, Priority
WORDS=['invoice','contract','report','letter','memo','tax','shipment','order','delivery','meeting']

def run():
    ensure_db_initialized(); S=get_sessionmaker()
    with S() as s:
        if s.query(Document).count()>0: return
        for i in range(30):
            d=Document(title=f'Sample {random.choice(WORDS)} {i+1}', document_number=f'INV-2025-{i+1:03d}', document_date=datetime.date(2025, random.randint(1,8), random.randint(1,28)), sender='Acme Corp', recipient='Contoso LLC', description='Auto-seeded sample document.', status=random.choice(list(Status)), priority=random.choice(list(Priority)), tags_csv='sample,seed')
            s.add(d)
        s.commit()
