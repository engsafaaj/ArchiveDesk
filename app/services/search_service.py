from sqlalchemy import text
from typing import Any,Dict,List
from ..data.models import Document,DocumentFile
from ..data.db import get_sessionmaker
class SearchService:
    def __init__(self,SessionLocal): self.SessionLocal=SessionLocal
    def refresh_fts_for_document(self, did:str):
        with self.SessionLocal() as s:
            doc=s.get(Document,did)
            if not doc or doc.is_deleted:
                s.execute(text('DELETE FROM doc_search WHERE document_id=:id'), {'id':did}); s.commit(); return
            files=s.query(DocumentFile).filter_by(document_id=did).all(); ocr_text=' '.join([f.ocr_text or '' for f in files if f.ocr_text])
            fields={'document_id':did,'title':doc.title or '','document_number':doc.document_number or '','sender':doc.sender or '','recipient':doc.recipient or '','description':doc.description or '','tags':doc.tags_csv or '','ocr_text':ocr_text or ''}
            s.execute(text('DELETE FROM doc_search WHERE document_id=:id'), {'id':did});
            s.execute(text("""
                INSERT INTO doc_search(document_id,title,document_number,sender,recipient,description,tags,ocr_text)
                VALUES (:document_id,:title,:document_number,:sender,:recipient,:description,:tags,:ocr_text)
            """), fields); s.commit()
    def search_documents(self, q:Dict[str,Any])->List[Dict[str,Any]]:
        with self.SessionLocal() as s:
            where=['d.is_deleted = 0']; params={}; join_fts=False
            if q.get('q'): join_fts=True; where.append('doc_search MATCH :fts'); params['fts']=q['q']
            if q.get('sender'): where.append('d.sender LIKE :sender'); params['sender']=f"%{q['sender']}%"
            if q.get('recipient'): where.append('d.recipient LIKE :recipient'); params['recipient']=f"%{q['recipient']}%"
            if q.get('tags'): where.append('d.tags_csv LIKE :tags'); params['tags']=f"%{q['tags']}%"
            if q.get('status'): where.append('d.status = :status'); params['status']=q['status']
            if q.get('priority'): where.append('d.priority = :priority'); params['priority']=q['priority']
            if q.get('from_date'): where.append('d.document_date >= :from_date'); params['from_date']=q['from_date']
            if q.get('to_date'): where.append('d.document_date <= :to_date'); params['to_date']=q['to_date']
            where_sql=' AND '.join(where) if where else '1=1'
            sql='''
                SELECT d.id as Id, d.title as Title, d.document_number as DocumentNumber,
                       d.document_date as DocumentDate, d.sender as Sender, d.recipient as Recipient,
                       d.tags_csv as Tags, d.created_at as CreatedAt, d.updated_at as UpdatedAt,
                       (SELECT COUNT(1) FROM document_files f WHERE f.document_id = d.id) as FileCount,
                       d.status as Status, d.priority as Priority
                FROM documents d
            '''
            if join_fts: sql += ' JOIN doc_search ON doc_search.document_id = d.id '
            sql += f' WHERE {where_sql} ORDER BY d.updated_at DESC LIMIT 1000'
            rows=s.execute(text(sql), params).mappings().all(); return [dict(r) for r in rows]
