import os,shutil,hashlib,mimetypes,uuid
from dataclasses import dataclass
from typing import List,Tuple
from PIL import Image
import fitz
from ..config import FILES_DIR,THUMBS_DIR
from ..data.repositories import DocumentRepository
from ..data.db import get_sessionmaker
@dataclass
class SavedFile: id:str; path:str
class FileStorageService:
    def __init__(self): self.repo=DocumentRepository(get_sessionmaker())
    @staticmethod
    def sha256_of_file(p:str)->str:
        h=hashlib.sha256();
        with open(p,'rb') as f:
            for c in iter(lambda:f.read(8192),b''): h.update(c)
        return h.hexdigest()
    @staticmethod
    def temp_save_pil(img):
        import tempfile
        p=os.path.join(tempfile.gettempdir(), f'archivedesk_scan_{uuid.uuid4().hex}.png'); img.save(p,'PNG'); return p
    def _thumb_path_for(self, fid:str)->str:
        THUMBS_DIR.mkdir(parents=True, exist_ok=True); return str(THUMBS_DIR/f"{fid}.png")
    def _doc_dir(self, did:str)->str:
        d=FILES_DIR/did; os.makedirs(d, exist_ok=True); return str(d)
    def ingest_files(self, did:str, files_and_primary:List[Tuple[str,bool]]):
        saved=[]
        for src,is_primary in files_and_primary:
            if not os.path.isfile(src): continue
            name=os.path.basename(src); ext=os.path.splitext(name)[1].lower(); mime,_=mimetypes.guess_type(name); size=os.path.getsize(src); sha=self.sha256_of_file(src)
            dst=os.path.join(self._doc_dir(did), name); base,extn=os.path.splitext(dst); i=1
            while os.path.exists(dst): dst=f"{base} ({i}){extn}"; i+=1
            shutil.copy2(src,dst)
            page_count=None; thumb_path=None
            if ext=='.pdf':
                try:
                    doc=fitz.open(dst); page_count=len(doc)
                    if page_count>0:
                        pix=doc[0].get_pixmap(dpi=96); thumb_path=self._thumb_path_for(uuid.uuid4().hex); pix.save(thumb_path)
                except Exception: pass
            elif ext in ['.png','.jpg','.jpeg','.bmp','.gif','.tif','.tiff']:
                try:
                    im=Image.open(dst); im.thumbnail((400,400)); thumb_path=self._thumb_path_for(uuid.uuid4().hex); im.save(thumb_path,'PNG')
                except Exception: pass
            f=self.repo.add_file(document_id=did, original_file_name=name, mime_type=mime or 'application/octet-stream', extension=ext, file_size_bytes=size, sha256=sha, storage_path=os.path.relpath(dst, start=str(FILES_DIR)), is_primary=is_primary, page_count=page_count, thumbnail_path=os.path.relpath(thumb_path, start=str(THUMBS_DIR)) if thumb_path else None, ocr_text=None)
            saved.append(SavedFile(id=f.id, path=dst))
        return saved
