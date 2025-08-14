from PySide6.QtWidgets import QWidget,QLabel,QVBoxLayout
from PySide6.QtCore import Qt,QTimer
class Toast(QWidget):
    def __init__(self,text,parent=None,timeout_ms=2000):
        super().__init__(parent); self.setWindowFlags(Qt.ToolTip); v=QVBoxLayout(self); v.addWidget(QLabel(text)); QTimer.singleShot(timeout_ms,self.close)
