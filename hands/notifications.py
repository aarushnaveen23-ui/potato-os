from PySide6.QtWidgets import QSystemTrayIcon

class NotificationService:
    def __init__(self,tray=None): self.tray=tray
    def show(self,title,message):
        if self.tray and self.tray.isVisible():
            self.tray.showMessage(str(title)[:80],str(message)[:300],QSystemTrayIcon.Information,5000)
