import subprocess
import sys
from safety.policy import ALLOWED_APPS

class AppLauncher:
    """Launch only named applications from the repository's fixed allowlist."""
    def launch(self,name):
        key=str(name or "").strip().lower()
        if key not in ALLOWED_APPS: raise PermissionError("App is not approved.")
        if sys.platform!="win32": raise OSError("This launcher currently supports Windows.")
        subprocess.Popen([ALLOWED_APPS[key]],shell=False,close_fds=True)
        return f"Started {key}."
