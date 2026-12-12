from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit,
    QListWidget, QListWidgetItem, QFileDialog, QComboBox
)


class GeminiSettingsPanel(QWidget):
    save_key = Signal(str, str)
    test_key = Signal(str, str)
    remove_key_requested = Signal()

    def __init__(self):
        super().__init__()
        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(12)

        title = QLabel("POTATO AI · Gemini Settings")
        title.setStyleSheet("font-size:24px;font-weight:800")
        root.addWidget(title)

        intro = QLabel(
            "POTATO's desktop agent, memory, tools and PC controls run in this Python app. "
            "Gemini API provides the language reasoning and coding responses."
        )
        intro.setWordWrap(True)
        root.addWidget(intro)

        root.addWidget(QLabel("Gemini model ID"))
        self.model = QLineEdit("gemini-3.5-flash-lite")
        self.model.setPlaceholderText("Enter a model ID available to your Gemini API key")
        root.addWidget(self.model)

        root.addWidget(QLabel("Gemini API key"))
        self.key = QLineEdit()
        self.key.setEchoMode(QLineEdit.EchoMode.Password)
        self.key.setPlaceholderText("Paste your new API key here inside POTATO OS")
        root.addWidget(self.key)

        row = QHBoxLayout()
        save = QPushButton("Save API settings")
        save.setObjectName("Primary")
        save.clicked.connect(lambda: self.save_key.emit(self.key.text(), self.model.text()))
        test = QPushButton("Test Gemini connection")
        test.clicked.connect(lambda: self.test_key.emit(self.key.text(), self.model.text()))
        remove = QPushButton("Remove saved key")
        remove.clicked.connect(self.remove_key_requested.emit)
        row.addWidget(save)
        row.addWidget(test)
        row.addWidget(remove)
        root.addLayout(row)

        self.key_status = QLabel("Gemini API key is not configured.")
        self.key_status.setWordWrap(True)
        self.key_status.setObjectName("Muted")
        self.result = QLabel("")
        self.result.setWordWrap(True)
        root.addWidget(self.key_status)
        root.addWidget(self.result)
        root.addStretch()

        info = QLabel(
            "Security: saved keys are stored in the Windows Credential Vault, not in GitHub or source files. "
            "Chat history and Library indexes remain on this PC. Selected file excerpts are sent to Gemini "
            "only after you approve the in-app confirmation. Gemini usage has model, quota and account limits."
        )
        info.setWordWrap(True)
        info.setObjectName("Muted")
        root.addWidget(info)

class LibraryPanel(QWidget):
    index_folder_requested = Signal(str)
    search_requested = Signal(str)
    open_item_requested = Signal(int)

    def __init__(self):
        super().__init__()
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 20, 24, 20)
        root.setSpacing(12)
        title = QLabel("Private Library")
        title.setStyleSheet("font-size:24px;font-weight:800")
        root.addWidget(title)
        description = QLabel("Index only folders you choose. File names and excerpts stay local unless you approve sending relevant text to Gemini for a specific request.")
        description.setWordWrap(True)
        description.setObjectName("Muted")
        root.addWidget(description)
        row = QHBoxLayout()
        choose = QPushButton("＋ Add folder to Library")
        choose.setObjectName("Primary")
        choose.clicked.connect(self.choose_folder)
        self.search = QLineEdit()
        self.search.setPlaceholderText("Search indexed file names and text…")
        self.search.returnPressed.connect(self.run_search)
        search = QPushButton("Search")
        search.clicked.connect(self.run_search)
        row.addWidget(choose)
        row.addWidget(self.search, 1)
        row.addWidget(search)
        root.addLayout(row)
        self.status = QLabel("No Library folder indexed yet.")
        self.status.setObjectName("Muted")
        root.addWidget(self.status)
        self.items = QListWidget()
        self.items.itemDoubleClicked.connect(self._open_item)
        root.addWidget(self.items, 1)
        hint = QLabel("Double-click a result to open it with its normal Windows application.")
        hint.setObjectName("Muted")
        root.addWidget(hint)

    def choose_folder(self):
        folder = QFileDialog.getExistingDirectory(self, "Choose a folder to index in Private Library")
        if folder:
            self.index_folder_requested.emit(folder)

    def run_search(self):
        self.search_requested.emit(self.search.text().strip())

    def set_items(self, items):
        self.items.clear()
        for item in items:
            row = QListWidgetItem(f"📄  {item['display_name']}  ·  {item['extension']}")
            row.setData(Qt.ItemDataRole.UserRole, int(item["id"]))
            row.setToolTip(item["path"])
            self.items.addItem(row)

    def _open_item(self, item):
        value = item.data(Qt.ItemDataRole.UserRole)
        if value is not None:
            self.open_item_requested.emit(int(value))


class ProjectsPanel(QWidget):
    create_project_requested = Signal(str, str)
    open_project_requested = Signal(int)

    def __init__(self):
        super().__init__()
        root = QVBoxLayout(self)
        root.setContentsMargins(24, 20, 24, 20)
        root.setSpacing(12)
        title = QLabel("Projects")
        title.setStyleSheet("font-size:24px;font-weight:800")
        root.addWidget(title)
        description = QLabel("Create local Python, Web or empty workspaces under Documents/POTATO-OS-Projects.")
        description.setWordWrap(True)
        description.setObjectName("Muted")
        root.addWidget(description)
        row = QHBoxLayout()
        self.name = QLineEdit()
        self.name.setPlaceholderText("New project name")
        self.kind = QComboBox()
        self.kind.addItems(["python", "web", "empty"])
        create = QPushButton("Create project")
        create.setObjectName("Primary")
        create.clicked.connect(self.create)
        row.addWidget(self.name, 1)
        row.addWidget(self.kind)
        row.addWidget(create)
        root.addLayout(row)
        self.status = QLabel("Your local projects")
        self.status.setObjectName("Muted")
        root.addWidget(self.status)
        self.items = QListWidget()
        self.items.itemDoubleClicked.connect(self._open_item)
        root.addWidget(self.items, 1)
        open_button = QPushButton("Open selected project in File Manager")
        open_button.clicked.connect(self.open_selected)
        root.addWidget(open_button)

    def create(self):
        name = self.name.text().strip()
        if name:
            self.create_project_requested.emit(name, self.kind.currentText())
            self.name.clear()

    def set_projects(self, items):
        self.items.clear()
        for project in items:
            row = QListWidgetItem(f"📁  {project['name']}  ·  {project['project_type']}")
            row.setData(Qt.ItemDataRole.UserRole, int(project["id"]))
            row.setToolTip(project["path"])
            self.items.addItem(row)

    def open_selected(self):
        item = self.items.currentItem()
        if item is not None:
            self.open_project_requested.emit(int(item.data(Qt.ItemDataRole.UserRole)))

    def _open_item(self, item):
        self.open_project_requested.emit(int(item.data(Qt.ItemDataRole.UserRole)))
