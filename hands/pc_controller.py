import ctypes
import os
import subprocess
import sys
from models.commands import ActionType
from safety.policy import ALLOWED_APPS,ALLOWED_SETTINGS,SafetyPolicy

class PCController:
    """Windows shortcuts only. User/AI text is never passed to a shell."""
    def __init__(self,policy=None): self.policy=policy or SafetyPolicy()
    def execute(self,action):
        self.policy.validate(action)
        if sys.platform!="win32": raise OSError("PC controls are supported on Windows in this build.")
        if action.action_type==ActionType.OPEN_APP:
            subprocess.Popen([ALLOWED_APPS[action.target]],shell=False,close_fds=True)
            return f"Opened {action.target}."
        if action.action_type==ActionType.OPEN_SETTINGS:
            os.startfile(ALLOWED_SETTINGS[action.target])
            return f"Opened {action.target} settings."
        if action.action_type==ActionType.LOCK_PC:
            if not ctypes.windll.user32.LockWorkStation(): raise OSError("Windows did not accept the lock request.")
            return "Windows lock requested."
        if action.action_type==ActionType.OPEN_FILES: return "Open the File Manager panel."
        raise PermissionError("Unsupported action.")
