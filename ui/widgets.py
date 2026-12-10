from PySide6.QtWidgets import QFrame,QVBoxLayout,QLabel,QPushButton

class FeatureCard(QFrame):
    def __init__(self,title,description,action,parent=None):
        super().__init__(parent)
        self.setObjectName("Card")
        layout=QVBoxLayout(self)
        name=QLabel(title); name.setStyleSheet("font-size:15px;font-weight:700")
        body=QLabel(description); body.setWordWrap(True); body.setObjectName("Muted")
        button=QPushButton("Open"); button.clicked.connect(action)
        layout.addWidget(name); layout.addWidget(body); layout.addWidget(button)
