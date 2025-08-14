from PySide6.QtWidgets import QApplication
from .di import build_container
from .ui.main_window import MainWindow
from .config import DEFAULT_THEME, APP_NAME
import sys

def main():
    app=QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    c=build_container()
    w=MainWindow(c)
    w.show()
    sys.exit(app.exec())

if __name__=='__main__':
    main()
