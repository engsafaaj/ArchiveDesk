from PySide6.QtCore import Signal
from PySide6.QtWidgets import QWidget,QVBoxLayout,QLineEdit,QLabel,QComboBox,QDateEdit,QPushButton

class SearchPanel(QWidget):
    searchChanged=Signal(dict)
    def __init__(self):
        super().__init__(); self.setMinimumWidth(320)
        v=QVBoxLayout(self); self.q=QLineEdit(); self.q.setPlaceholderText('Search (FTS5)...')
        self.sender=QLineEdit(); self.sender.setPlaceholderText('Sender')
        self.recipient=QLineEdit(); self.recipient.setPlaceholderText('Recipient')
        self.tags=QLineEdit(); self.tags.setPlaceholderText('tags: tax, invoice')
        self.status=QComboBox(); self.status.addItem('Any'); self.status.addItems(['New','InProgress','Archived'])
        self.priority=QComboBox(); self.priority.addItem('Any'); self.priority.addItems(['Low','Normal','High','Urgent'])
        self.from_date=QDateEdit(); self.from_date.setCalendarPopup(True); self.from_date.setDisplayFormat('yyyy-MM-dd')
        self.to_date=QDateEdit(); self.to_date.setCalendarPopup(True); self.to_date.setDisplayFormat('yyyy-MM-dd')
        self.btn=QPushButton('Apply (Ctrl+F)'); self.btn.clicked.connect(self.emit_query); self.q.returnPressed.connect(self.emit_query)
        for w in [self.sender,self.recipient,self.tags]: w.returnPressed.connect(self.emit_query)
        for w in [self.q,self.sender,self.recipient,self.tags,self.status,self.priority,self.from_date,self.to_date]: v.addWidget(w if not isinstance(w,str) else QLabel(w))
        v.addWidget(self.btn); v.addStretch(1)
    def emit_query(self):
        q={
            'q': self.q.text().strip() or None,
            'sender': self.sender.text().strip() or None,
            'recipient': self.recipient.text().strip() or None,
            'tags': self.tags.text().strip() or None,
            'status': None if self.status.currentText()=='Any' else self.status.currentText(),
            'priority': None if self.priority.currentText()=='Any' else self.priority.currentText(),
            'from_date': self.from_date.date().toPython() if self.from_date.date().isValid() else None,
            'to_date': self.to_date.date().toPython() if self.to_date.date().isValid() else None,
        }
        self.searchChanged.emit(q)
