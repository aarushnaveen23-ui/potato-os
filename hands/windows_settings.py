import os
import sys
from safety.policy import ALLOWED_SETTINGS

class WindowsSettings:
    def open(self,page):
        key=str(page or "").strip().lower()
        if key not in ALLOWED_SETTINGS: raise PermissionError("Settings page is not approved.")
        if sys.platform!="win32": raise OSError("Windows Settings shortcuts are Windows-only.")
        os.startfile(ALLOWED_SETTINGS[key])
        return f"Opened {key} settings."
