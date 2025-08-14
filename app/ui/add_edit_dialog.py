from PySide6.QtWidgets import QDialog,QVBoxLayout,QFormLayout,QHBoxLayout,QLabel,QLineEdit,QTextEdit,QComboBox,QDateEdit,QPushButton,QListWidget,QListWidgetItem,QFileDialog,QMessageBox
from PySide6.QtCore import Qt
import os
from typing import Optional
from ..domain.enums import Status, Priority
from ..domain.dtos import DocumentDTO
from ..services.file_storage_service import FileStorageService
from ..data.repositories import DocumentRepository
from ..data.db import get_sessionmaker

class AddEditDialog(QDialog):
    def __init__(self,container,document_id:Optional[str]=None,parent=None):
        super().__init__(parent);self.setWindowTitle('Add/Edit Document');self.resize(800,600)
        self.container=container;self.repo=DocumentRepository(get_sessionmaker());self._document_id=document_id
        f=QFormLayout()
        self.title=QLineEdit();self.number=QLineEdit();self.doc_date=QDateEdit();self.doc_date.setCalendarPopup(True)
        self.sender=QLineEdit();self.recipient=QLineEdit();self.tags=QLineEdit();self.description=QTextEdit()
        self.status=QComboBox();self.status.addItems([s.name for s in Status]);self.priority=QComboBox();self.priority.addItems([p.name for p in Priority])
        f.addRow('Title*',self.title);f.addRow('Number',self.number);f.addRow('Document Date',self.doc_date);f.addRow('Sender',self.sender);f.addRow('Recipient',self.recipient);f.addRow('Tags (comma)',self.tags);f.addRow('Status',self.status);f.addRow('Priority',self.priority);f.addRow('Description',self.description)
        self.list=QListWidget()
        add_btn=QPushButton('Add Files');add_btn.clicked.connect(self.on_add_files)
        scan_btn=QPushButton('Scan');scan_btn.setEnabled(self.container.scan.available());scan_btn.clicked.connect(self.on_scan)
        remove_btn=QPushButton('Remove Selected');remove_btn.clicked.connect(self.on_remove)
        make_primary_btn=QPushButton('Make Primary');make_primary_btn.clicked.connect(self.on_make_primary)
        hl=QHBoxLayout();[hl.addWidget(x) for x in [add_btn,scan_btn,remove_btn,make_primary_btn]]
        save=QPushButton('Save');save_another=QPushButton('Save & Add Another');cancel=QPushButton('Cancel')
        save.clicked.connect(self.on_save);save_another.clicked.connect(lambda:self.on_save(add_another=True));cancel.clicked.connect(self.reject)
        bl=QHBoxLayout();bl.addStretch(1);[bl.addWidget(x) for x in [save,save_another,cancel]]
        v=QVBoxLayout(self);v.addLayout(f);v.addWidget(QLabel('Attachments'));v.addWidget(self.list,2);v.addLayout(hl);v.addLayout(bl)
        if self._document_id:self._load_existing()
    def _load_existing(self):
        d=self.repo.get(self._document_id);
        if not d:return
        self.title.setText(d.title or '');self.number.setText(d.document_number or '')
        if d.document_date:
            from PySide6.QtCore import QDate
            self.doc_date.setDate(QDate(d.document_date.year,d.document_date.month,d.document_date.day))
        self.sender.setText(d.sender or '');self.recipient.setText(d.recipient or '');self.tags.setText(d.tags_csv or '');self.description.setPlainText(d.description or '')
        self.status.setCurrentText(d.status.name);self.priority.setCurrentText(d.priority.name)
        for f in d.files:
            it=QListWidgetItem(f.original_file_name);it.setData(Qt.UserRole,("__existing__",f.id,f.is_primary));self.list.addItem(it)
    def on_add_files(self):
        paths,_=QFileDialog.getOpenFileNames(self,'Add Files')
        for p in paths:
            it=QListWidgetItem(os.path.basename(p));it.setData(Qt.UserRole,(p,False));self.list.addItem(it)
    def on_scan(self):
        imgs=self.container.scan.scan_dialog(self)
        for i,img in enumerate(imgs):
            tmp=FileStorageService.temp_save_pil(img)
            it=QListWidgetItem(f'scan_{i+1}.png');it.setData(Qt.UserRole,(tmp,False));self.list.addItem(it)
    def on_remove(self):
        for it in self.list.selectedItems(): self.list.takeItem(self.list.row(it))
    def on_make_primary(self):
        sel=[self.list.row(s) for s in self.list.selectedItems()]
        for i in range(self.list.count()):
            it=self.list.item(i);data=it.data(Qt.UserRole)
            if data is None: continue
            if len(data)==2: it.setData(Qt.UserRole,(data[0], i in sel))
            else: it.setData(Qt.UserRole,(data[0],data[1], i in sel))
    def _collect_dto(self)->DocumentDTO:
        t=self.title.text().strip()
        if not t: raise ValueError('Title is required.')
        dd=self.doc_date.date().toPython() if self.doc_date.date().isValid() else None
        return DocumentDTO(id=self._document_id,title=t,document_number=self.number.text().strip() or None,document_date=dd,sender=self.sender.text().strip() or None,recipient=self.recipient.text().strip() or None,description=self.description.toPlainText().strip() or None,status=self.status.currentText(),priority=self.priority.currentText(),tags_csv=self.tags.text().strip() or None)
    def on_save(self,add_another=False):
        try: dto=self._collect_dto()
        except Exception as e:
            QMessageBox.warning(self,'Validation',str(e));return
        if self._document_id: doc=self.repo.update_from_dto(dto)
        else: doc=self.repo.create_from_dto(dto); self._document_id=doc.id
        new_paths=[];primary=False
        for i in range(self.list.count()):
            it=self.list.item(i);data=it.data(Qt.UserRole)
            if data is None: continue
            if len(data)==2 and data[0] != '__existing__': new_paths.append((data[0],data[1])); primary = primary or bool(data[1])
            elif len(data)==3 and data[0]=='__existing__': self.repo.set_file_primary(data[1], bool(data[2])); primary = primary or bool(data[2])
        saved=self.container.file_storage.ingest_files(self._document_id,new_paths)
        if not primary and saved: self.repo.set_file_primary(saved[0].id, True)
        self.container.search.refresh_fts_for_document(self._document_id)
        QMessageBox.information(self,'Saved','Document saved.' if not add_another else 'Document saved. Add another.')
        if add_another:
            self.accept(); d=AddEditDialog(self.container,parent=self.parent()); d.exec()
        else:
            self.accept()
