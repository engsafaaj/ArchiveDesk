from sqlalchemy import text
from sqlalchemy.engine import Engine

def ensure_fts(engine:Engine):
    with engine.begin() as c:
        c.execute(text("""
            CREATE VIRTUAL TABLE IF NOT EXISTS doc_search USING fts5(
                document_id UNINDEXED,
                title, document_number, sender, recipient, description, tags, ocr_text,
                tokenize='porter'
            );
        """))
