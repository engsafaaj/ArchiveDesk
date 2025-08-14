from PySide6.QtWidgets import (
    QMainWindow, QWidget, QTableView, QVBoxLayout, QToolBar,
    QFileDialog, QMessageBox, QStatusBar, QLabel, QSplitter,
    QAbstractItemView
)
from PySide6.QtGui import QAction
from PySide6.QtCore import Qt, QAbstractTableModel, QModelIndex
import datetime

from ..services.search_service import SearchService
from ..data.repositories import DocumentRepository
from ..data.db import get_sessionmaker
from .add_edit_dialog import AddEditDialog
from .view_dialog import ViewDialog
from .widgets.search_panel import SearchPanel


class DocumentTableModel(QAbstractTableModel):
    headers = [
        "Id", "Title", "DocumentNumber", "DocumentDate", "Sender", "Recipient",
        "Tags", "CreatedAt", "UpdatedAt", "FileCount", "Status", "Priority"
    ]

    def __init__(self, rows):
        super().__init__()
        self._rows = rows

    def rowCount(self, parent=QModelIndex()):
        return len(self._rows)

    def columnCount(self, parent=QModelIndex()):
        return len(self.headers)

    def data(self, index, role=Qt.DisplayRole):
        if not index.isValid():
            return None
        row = self._rows[index.row()]
        key = self.headers[index.column()]
        if role == Qt.DisplayRole:
            v = row.get(key)
            if isinstance(v, (datetime.date, datetime.datetime)):
                return v.strftime("%Y-%m-%d %H:%M") if isinstance(v, datetime.datetime) else v.strftime("%Y-%m-%d")
            return "" if v is None else str(v)
        return None

    def headerData(self, section, orientation, role):
        if role == Qt.DisplayRole and orientation == Qt.Horizontal:
            return self.headers[section]
        return None

    def row(self, i):
        return self._rows[i]

    def update_rows(self, rows):
        self.beginResetModel()
        self._rows = rows
        self.endResetModel()


class MainWindow(QMainWindow):
    def __init__(self, container):
        super().__init__()
        self.container = container
        self.setWindowTitle("ArchiveDesk")
        self.resize(1200, 700)

        self.repo = DocumentRepository(get_sessionmaker())
        self.search_service: SearchService = container.search

        # Toolbar + actions
        tb = QToolBar("Main")
        self.addToolBar(tb)

        addA = QAction("Add", self);      addA.setShortcut("Ctrl+N")
        editA = QAction("Edit", self)
        delA = QAction("Delete", self)
        viewA = QAction("View", self)
        printA = QAction("Print", self)
        exportA = QAction("Export", self)
        refA = QAction("Refresh", self);  refA.setShortcut("F5")

        for a in [addA, editA, delA, viewA, printA, exportA, refA]:
            tb.addAction(a)

        addA.triggered.connect(self.add_document)
        editA.triggered.connect(self.edit_document)
        delA.triggered.connect(self.delete_document)
        viewA.triggered.connect(self.view_document)
        printA.triggered.connect(self.print_document)
        exportA.triggered.connect(self.export_documents)
        refA.triggered.connect(self.refresh)

        # Status bar
        self.status = QStatusBar()
        self.setStatusBar(self.status)
        self.info = QLabel("Ready")
        self.status.addWidget(self.info)

        # Table + search panel
        self.table = QTableView()
        self.table.doubleClicked.connect(self.view_document)

        self.search_panel = SearchPanel()
        self.search_panel.searchChanged.connect(self.on_search_changed)

        splitter = QSplitter()
        splitter.addWidget(self.search_panel)
        splitter.addWidget(self.table)
        splitter.setStretchFactor(1, 1)

        root = QWidget()
        layout = QVBoxLayout(root)
        layout.addWidget(splitter)
        self.setCentralWidget(root)

        self._rows = []
        self.refresh()

    def on_search_changed(self, q):
        self.refresh(q)

    def _selected_id(self):
        idx = self.table.currentIndex()
        if not idx.isValid():
            return None
        return self.model.row(idx.row()).get("Id")

    def refresh(self, q=None):
        rows = self.search_service.search_documents(q or {})
        self._rows = rows
        if not hasattr(self, "model"):
            self.model = DocumentTableModel(rows)
            self.table.setModel(self.model)
            # ✅ Correct enum usage in PySide6:
            self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
            self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
            self.table.setSortingEnabled(True)
        else:
            self.model.update_rows(rows)
        self.info.setText(f"{len(rows)} documents")

    def add_document(self):
        d = AddEditDialog(self.container, parent=self)
        if d.exec():
            self.refresh()

    def edit_document(self):
        did = self._selected_id()
        if not did:
            QMessageBox.information(self, "Edit", "Select a document.")
            return
        d = AddEditDialog(self.container, document_id=did, parent=self)
        if d.exec():
            self.refresh()

    def delete_document(self):
        did = self._selected_id()
        if not did:
            QMessageBox.information(self, "Delete", "Select a document.")
            return
        self.repo.soft_delete(did)
        self.refresh()

    def view_document(self):
        did = self._selected_id()
        if not did:
            return
        d = ViewDialog(self.container, document_id=did, parent=self)
        d.exec()

    def print_document(self):
        did = self._selected_id()
        if not did:
            QMessageBox.information(self, "Print", "Select a document.")
            return
        self.container.print.print_document(self.repo.get(did), parent=self)

    def export_documents(self):
        folder = QFileDialog.getExistingDirectory(self, "Export to Folder")
        if not folder:
            return
        did = self._selected_id()
        ids = [did] if did else [r["Id"] for r in self._rows]
        self.container.export.export_documents(ids, folder, self.repo)
        QMessageBox.information(self, "Export", "Done.")
