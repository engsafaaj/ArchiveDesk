from PySide6.QtWidgets import QWidget,QVBoxLayout,QLabel,QScrollArea
from PySide6.QtCore import Qt
try:
    from PySide6.QtPdf import QPdfDocument
    from PySide6.QtPdfWidgets import QPdfView
    HAS=True
except Exception:
    HAS=False
class PdfPreview(QWidget):
    def __init__(self,path:str):
        super().__init__(); v=QVBoxLayout(self)
        if HAS:
            d=QPdfDocument(self); d.load(path); vw=QPdfView(); vw.setDocument(d); v.addWidget(vw)
        else:
            import fitz
            from PySide6.QtGui import QImage,QPixmap
            doc=fitz.open(path); sc=QScrollArea(); sc.setWidgetResizable(True); lbl=QLabel(); lbl.setAlignment(Qt.AlignTop|Qt.AlignHCenter)
            if len(doc)>0:
                pix=doc[0].get_pixmap(dpi=120); img=QImage.fromData(pix.tobytes('png'),'PNG'); lbl.setPixmap(QPixmap.fromImage(img))
            sc.setWidget(lbl); v.addWidget(sc)
