# PyInstaller one-file Windows build.
from PyInstaller.utils.hooks import collect_all

datas=[]
binaries=[]
hiddenimports=[
    "PySide6.QtCore","PySide6.QtGui","PySide6.QtWidgets",
    "pyttsx3.drivers.sapi5","keyring.backends.Windows",
]
for package in ("PySide6","shiboken6","sounddevice","pyttsx3","keyring","psutil","platformdirs"):
    try:
        package_datas,package_binaries,package_hidden=collect_all(package)
        datas += package_datas
        binaries += package_binaries
        hiddenimports += package_hidden
    except Exception:
        pass

a=Analysis(
    ["app.py"],
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=["tkinter","notebook","IPython"],
    noarchive=False,
)
pyz=PYZ(a.pure)
exe=EXE(
    pyz,a.scripts,a.binaries,a.datas,[],
    name="POTATO-OS",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
)
