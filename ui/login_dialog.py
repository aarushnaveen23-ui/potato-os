from PySide6.QtCore import Qt
from PySide6.QtWidgets import QDialog,QVBoxLayout,QHBoxLayout,QLabel,QLineEdit,QPushButton
from services.auth_service import AuthenticationError

class LoginDialog(QDialog):
    def __init__(self,auth,parent=None):
        super().__init__(parent)
        self.auth=auth
        self.username=""
        self.signup=not auth.has_accounts
        self.setWindowTitle("POTATO OS account")
        self.setMinimumWidth(400)
        layout=QVBoxLayout(self)
        layout.setContentsMargins(28,26,28,24)
        layout.setSpacing(12)
        logo=QLabel("🥔")
        logo.setStyleSheet("font-size:44px")
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(logo)
        self.heading=QLabel()
        self.heading.setStyleSheet("font-size:22px;font-weight:700")
        self.heading.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.heading)
        subtitle=QLabel("Your login is local to this computer. No online account is required.")
        subtitle.setWordWrap(True); subtitle.setObjectName("Muted")
        layout.addWidget(subtitle)
        self.user=QLineEdit(); self.user.setPlaceholderText("Username (3–24 characters)")
        self.password=QLineEdit(); self.password.setPlaceholderText("Password (at least 8 characters)")
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm=QLineEdit(); self.confirm.setPlaceholderText("Confirm password")
        self.confirm.setEchoMode(QLineEdit.EchoMode.Password)
        layout.addWidget(QLabel("Username")); layout.addWidget(self.user)
        layout.addWidget(QLabel("Password")); layout.addWidget(self.password)
        layout.addWidget(self.confirm)
        buttons=QHBoxLayout()
        self.submit=QPushButton(); self.submit.setObjectName("Primary")
        self.submit.clicked.connect(self.submit_form); buttons.addWidget(self.submit)
        self.switch=QPushButton(); self.switch.clicked.connect(self.toggle_mode)
        buttons.addWidget(self.switch); layout.addLayout(buttons)
        self.message=QLabel(""); self.message.setWordWrap(True)
        self.message.setStyleSheet("color:#a4472e"); layout.addWidget(self.message)
        self.password.returnPressed.connect(self.submit_form)
        self.update_mode()
        self.user.setFocus()

    def update_mode(self):
        self.heading.setText("Create your local account" if self.signup else "Welcome back")
        self.confirm.setVisible(self.signup)
        self.submit.setText("Create account" if self.signup else "Log in")
        self.switch.setText("I already have an account" if self.signup else "Create account")
        self.switch.setVisible(self.auth.has_accounts)
        self.message.clear()

    def toggle_mode(self):
        if not self.auth.has_accounts: return
        self.signup=not self.signup
        self.update_mode()

    def submit_form(self):
        try:
            name=self.user.text()
            password=self.password.text()
            if self.signup:
                if password!=self.confirm.text():
                    raise AuthenticationError("The passwords do not match.")
                self.username=self.auth.register(name,password)
            else:
                self.username=self.auth.authenticate(name,password)
            self.password.clear(); self.confirm.clear()
            self.accept()
        except AuthenticationError as exc:
            self.message.setText(str(exc))
        except Exception as exc:
            self.message.setText(f"Could not complete login: {exc}")
