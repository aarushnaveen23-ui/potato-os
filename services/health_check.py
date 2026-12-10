import importlib.util
import platform
import sys

REQUIRED_MODULES=("PySide6","requests","platformdirs","keyring","psutil","numpy","sounddevice","pyttsx3")

def run_diagnostics():
    modules={name:importlib.util.find_spec(name) is not None for name in REQUIRED_MODULES}
    return {"python":sys.version.split()[0],"platform":platform.platform(),"modules":modules,
            "all_modules_found":all(modules.values())}
