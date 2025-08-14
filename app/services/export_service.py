import os,json,shutil,zipfile
from datetime import datetime
from ..data.repositories import DocumentRepository
from ..config import FILES_DIR
class ExportService:
    def export_documents(self, ids, target_folder:str, repo:DocumentRepository, as_zip:bool=False):
        os.makedirs(target_folder, exist_ok=True)
        if as_zip:
            zpath=os.path.join(target_folder, f"ArchiveDeskExport_{datetime.now().strftime('%Y%m%d_%H%M%S')}.zip")
            with zipfile.ZipFile(zpath,'w',zipfile.ZIP_DEFLATED) as z:
                for id in ids: self._add(z,id,repo)
            return zpath
        for id in ids:
            d=repo.get(id)
            if not d: continue
            folder=os.path.join(target_folder, f"{d.title}_{d.id[:8]}")
            os.makedirs(folder, exist_ok=True)
            meta={"id":d.id,"title":d.title,"document_number":d.document_number,"date":str(d.document_date),"sender":d.sender,"recipient":d.recipient,"tags":d.tags_csv,"status":d.status.name,"priority":d.priority.name}
            with open(os.path.join(folder,'metadata.json'),'w',encoding='utf-8') as f: json.dump(meta,f,ensure_ascii=False,indent=2)
            for f in d.files:
                src=f.absolute_path(); dst=os.path.join(folder, os.path.basename(src));
                if os.path.isfile(src): shutil.copy2(src,dst)
    def _add(self,z,id,repo):
        d=repo.get(id)
        if not d: return
        base=f"{d.title}_{d.id[:8]}"; meta={"id":d.id,"title":d.title,"document_number":d.document_number,"date":str(d.document_date),"sender":d.sender,"recipient":d.recipient,"tags":d.tags_csv,"status":d.status.name,"priority":d.priority.name}
        z.writestr(f"{base}/metadata.json", json.dumps(meta, ensure_ascii=False, indent=2))
        for f in d.files:
            src=f.absolute_path()
            if os.path.isfile(src): z.write(src, f"{base}/{os.path.basename(src)}")
