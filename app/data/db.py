from sqlalchemy import create_engine,event
from sqlalchemy.orm import sessionmaker
from .models import Base
from .fts import ensure_fts
from ..config import DB_PATH, DATA_DIR
_engine=None; _SessionLocal=None

def get_engine():
    global _engine
    if _engine is None:
        url=f'sqlite:///{DB_PATH}'
        _engine=create_engine(url, echo=False, future=True)
        @event.listens_for(_engine,'connect')
        def _pragma(conn, rec):
            cur=conn.cursor(); cur.execute('PRAGMA foreign_keys=ON'); cur.execute('PRAGMA journal_mode=WAL'); cur.close()
    return _engine

def get_sessionmaker():
    global _SessionLocal
    if _SessionLocal is None: _SessionLocal=sessionmaker(bind=get_engine(), autoflush=False, expire_on_commit=False, future=True)
    return _SessionLocal

def ensure_db_initialized():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    eng=get_engine(); Base.metadata.create_all(eng); ensure_fts(eng)
