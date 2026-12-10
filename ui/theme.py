def apply_theme(app):
    app.setStyle("Fusion")
    app.setStyleSheet("""
    QWidget{font-family:'Segoe UI';font-size:10pt;color:#493824}
    QMainWindow,QDialog{background:#fff1d5}
    QWidget#TopBar{background:#fff9ed;border-bottom:1px solid #ead2ad}
    QWidget#TaskBar{background:#fff9ed;border-top:1px solid #ead2ad}
    QPushButton{background:#f4e4c9;border:1px solid #e7cfaa;border-radius:10px;padding:9px 13px}
    QPushButton:hover{background:#f9e9cf;border-color:#d9a66a}
    QPushButton#Primary{background:#bd762f;color:white;border:1px solid #a96326;font-weight:700}
    QLineEdit,QTextEdit,QPlainTextEdit,QListWidget,QComboBox{background:#fffdf8;border:1px solid #e5d2b5;border-radius:9px;padding:8px}
    QLabel#Muted{color:#917d62}
    """)
