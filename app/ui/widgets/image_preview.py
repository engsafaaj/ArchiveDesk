from PySide6.QtWidgets import QWidget,QVBoxLayout,QLabel,QScrollArea
from PySide6.QtGui import QPixmap
from PySide6.QtCore import Qt
class ImagePreview(QWidget):
    def __init__(self,path:str):
        super().__init__(); v=QVBoxLayout(self); sc=QScrollArea(); sc.setWidgetResizable(True); lbl=QLabel(); lbl.setAlignment(Qt.AlignCenter); sc.setWidget(lbl); v.addWidget(sc); lbl.setPixmap(QPixmap(path))
