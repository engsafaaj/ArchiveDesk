import os
from PIL import Image
class ScanningService:
    def available(self)->bool:
        if os.name!='nt': return False
        try:
            import comtypes  # noqa
            return True
        except Exception:
            return False
    def scan_dialog(self,parent=None):
        if not self.available():
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.information(parent,'Scan','Scanning not available. Use Add Files.'); return []
        try:
            import comtypes.client
            wia=comtypes.client.CreateObject('WIA.CommonDialog'); imgfile=wia.ShowAcquireImage(); img=Image.open(imgfile.FileData.BinaryData)
            return [img]
        except Exception:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.warning(parent,'Scan','Scanning failed or cancelled.'); return []
