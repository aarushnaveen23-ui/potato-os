from __future__ import annotations
import sys
from PySide6.QtWidgets import QApplication,QDialog,QMessageBox
from core.paths import AppPaths
from core.logging_setup import configure_logging
from data.database import Database
from services.auth_service import AuthService
from ui.login_dialog import LoginDialog
from ui.main_window import MainWindow
from ui.theme import apply_theme

def main():
    app=QApplication(sys.argv)
    app.setApplicationName("POTATO OS")
    app.setOrganizationName("PotatoKingdom")
    apply_theme(app)
    paths=AppPaths.discover()
    logger=configure_logging(paths)
    database=Database(paths.database)
    login=LoginDialog(AuthService(database))
    if login.exec()!=QDialog.DialogCode.Accepted or not login.username:
        return 0
    try:
        window=MainWindow(login.username,paths,database,logger)
        window.show()
        return app.exec()
    except Exception as exc:
        logger.exception("Startup failed")
        QMessageBox.critical(None,"POTATO OS",f"Could not start POTATO OS:\\n{exc}")
        return 1

if __name__=="__main__":
    raise SystemExit(main())
