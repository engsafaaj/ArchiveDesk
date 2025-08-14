from PySide6.QtWidgets import QDialog,QVBoxLayout,QHBoxLayout,QLabel,QPushButton,QListWidget,QListWidgetItem,QWidget,QMessageBox,QFileDialog
from PySide6.QtCore import Qt,QUrl
from PySide6.QtGui import QDesktopServices
from ..data.repositories import DocumentRepository
from ..data.db import get_sessionmaker
from .widgets.image_preview import ImagePreview
from .widgets.pdf_preview import PdfPreview
import os

class ViewDialog(QDialog):
    def __init__(self,container,document_id:str,parent=None):
        super().__init__(parent);self.setWindowTitle('View Document');self.resize(1000,700);self.container=container
        self.repo=DocumentRepository(get_sessionmaker()); self.doc=self.repo.get(document_id)
        left=QVBoxLayout(); left_w=QWidget(); left_w.setLayout(left)
        meta=QLabel(self._metadata_html()); meta.setTextFormat(Qt.RichText); meta.setWordWrap(True)
        left.addWidget(QLabel('<b>Metadata</b>')); left.addWidget(meta)
        self.attach=QListWidget()
        for f in self.doc.files:
            it=QListWidgetItem(f.original_file_name); it.setData(Qt.UserRole,f.id); self.attach.addItem(it)
        self.attach.currentItemChanged.connect(self._on_attachment_changed)
        left.addWidget(QLabel('<b>Attachments</b>')); left.addWidget(self.attach,2)
        btns=QHBoxLayout(); open_ext=QPushButton('Open Externally'); print_btn=QPushButton('Print Current'); export_btn=QPushButton('Export All')
        open_ext.clicked.connect(self._open_external); print_btn.clicked.connect(self._print_current); export_btn.clicked.connect(self._export_all)
        [btns.addWidget(x) for x in [open_ext,print_btn,export_btn]]; left.addLayout(btns)
        self.preview_stack=QVBoxLayout(); self.preview_widget=QWidget(); self.preview_widget.setLayout(self.preview_stack)
        layout=QHBoxLayout(self); layout.addWidget(left_w,1); layout.addWidget(self.preview_widget,2)
        if self.attach.count()>0: self.attach.setCurrentRow(0)
    def _metadata_html(self)->str:
        d=self.doc
        return f"""
        <div>
          <p><b>Title:</b> {d.title or ''}</p>
          <p><b>Number:</b> {d.document_number or ''}</p>
          <p><b>Date:</b> {d.document_date or ''}</p>
          <p><b>Sender:</b> {d.sender or ''}</p>
          <p><b>Recipient:</b> {d.recipient or ''}</p>
          <p><b>Status:</b> {d.status.name}</p>
          <p><b>Priority:</b> {d.priority.name}</p>
          <p><b>Tags:</b> {d.tags_csv or ''}</p>
          <p><b>CreatedAt:</b> {d.created_at}</p>
          <p><b>UpdatedAt:</b> {d.updated_at}</p>
        </div>
        """
    def _on_attachment_changed(self,cur,prev):
        while self.preview_stack.count():
            it=self.preview_stack.takeAt(0); w=it.widget();
            if w: w.deleteLater()
        if not cur: return
        file_id=cur.data(Qt.UserRole); f=self.repo.get_file(file_id)
        if f.extension.lower() in ['.png','.jpg','.jpeg','.bmp','.gif','.tif','.tiff']:
            w=ImagePreview(f.absolute_path()); self.preview_stack.addWidget(w)
        elif f.extension.lower()=='.pdf':
            w=PdfPreview(f.absolute_path()); self.preview_stack.addWidget(w)
        else:
            self.preview_stack.addWidget(QLabel("No inline preview. Use 'Open Externally'."))
    def _open_external(self):
        it=self.attach.currentItem();
        if not it:return
        file_id=it.data(Qt.UserRole); path=self.repo.get_file(file_id).absolute_path()
        if os.name=='nt': os.startfile(path)
        else: QDesktopServices.openUrl(QUrl.fromLocalFile(path))
    def _print_current(self):
        it=self.attach.currentItem();
        if not it:return
        file_id=it.data(Qt.UserRole); self.container.print.print_file(self.repo.get_file(file_id), parent=self)
    def _export_all(self):
        folder=QFileDialog.getExistingDirectory(self,'Export to Folder');
        if not folder:return
        self.container.export.export_documents([self.doc.id], folder, self.repo)
