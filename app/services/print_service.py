from PySide6.QtPrintSupport import QPrinter,QPrintDialog
from PySide6.QtGui import QPainter,QImage
from PySide6.QtWidgets import QWidget,QMessageBox
class PrintService:
    def print_document(self, doc, parent: QWidget=None):
        if not doc or not doc.files:
            QMessageBox.information(parent,'Print','No attachments to print.'); return
        primary=next((f for f in doc.files if f.is_primary), doc.files[0]); self.print_file(primary,parent)
    def print_file(self, file, parent: QWidget=None):
        ext=file.extension.lower(); printer=QPrinter(QPrinter.HighResolution); dlg=QPrintDialog(printer,parent)
        if dlg.exec() != QPrintDialog.Accepted: return
        if ext=='.pdf':
            try:
                import fitz
                doc=fitz.open(file.absolute_path());
                if len(doc)==0: return
                page=doc[0]; pix=page.get_pixmap(dpi=150)
                img=QImage.fromData(pix.tobytes('png'),'PNG')
                p=QPainter(printer); rect=p.viewport(); sz=img.size(); sz.scale(rect.size(),1); p.setViewport(rect.x(),rect.y(),sz.width(),sz.height()); p.setWindow(img.rect()); p.drawImage(0,0,img); p.end()
            except Exception:
                QMessageBox.warning(parent,'Print','PDF print failed.')
        else:
            img=QImage(file.absolute_path())
            if img.isNull(): QMessageBox.warning(parent,'Print','Unsupported format.'); return
            p=QPainter(printer); rect=p.viewport(); sz=img.size(); sz.scale(rect.size(),1); p.setViewport(rect.x(),rect.y(),sz.width(),sz.height()); p.setWindow(img.rect()); p.drawImage(0,0,img); p.end()
