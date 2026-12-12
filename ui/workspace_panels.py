from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QLineEdit,
    QListWidget, QListWidgetItem, QFileDialog, QComboBox
)


class LocalSettingsPanel(QWidget):
    save_key = Signal(str, str, str)
    test_key = Signal(str, str)
    test_local = Signal()

    def __init__(self):
        super().__init__()
        root = QVBoxLayout(self)
        title = QLabel("AI Brain & Voice Settings")
        title.setStyleSheet("font-size:22px;font-weight:700")
        root.addWidget(title)
        intro = QLabel("Main chat brain runs locally through Ollama. Private Library excerpts stay on this PC.")
        intro.setWordWrap(True)
        root.addWidget(intro)
        self.local_model = QLineEdit("qwen2.5-coder:7b")
        self.local_model.setPlaceholderText("Exact model name shown by ollama list")
        root.addWidget(QLabel("Local reasoning / coding model"))
        root.addWidget(self.local_model)
        self.model = QLineEdit("gemini-3.5-flash-lite")
        self.model.setPlaceholderText("Gemini model used only for optional voice transcription")
        root.addWidget(QLabel("Gemini speech transcription model"))
        root.addWidget(self.model)
        self.key = QLineEdit()
        self.key.setEchoMode(QLineEdit.EchoMode.Password)
        self.key.setPlaceholderText("Optional Gemini API key for voice transcription")
        root.addWidget(QLabel("Optional Gemini API key"))
        root.addWidget(self.key)
        row = QHBoxLayout()
        save = QPushButton("Save AI settings")
        save.setObjectName("Primary")
        save.clicked.connect(lambda: self.save_key.emit(self.key.text(), self.model.text(), self.local_model.text()))
        test = QPushButton("Test Gemini voice connection")
        test.clicked.connect(lambda: self.test_key.emit(self.key.text(), self.model.text()))
        local_test = QPushButton("Test local brain")
        local_test.clicked.connect(self.test_local.emit)
        row.addWidget(save)
        row.addWidget(local_test)
        row.addWidget(test)
        root.addLayout(row)
        self.key_status = QLabel("Local inference has no cloud daily quota, but speed/context depend on your PC and model.")
        self.key_status.setWordWrap(True)
        self.key_status.setObjectName("Muted")
        self.result = QLabel("")
        self.result.setWordWrap(True)
        root.addWidget(self.key_status)
        root.addWidget(self.result)
        root.addStretch()
        info = QLabel("Gemini API is not storage. Chats, pins, Library indexes and Projects are stored locally in SQLite. Install Ollama and a model separately.")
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
        description = QLabel("Index only folders you choose. Text remains in the local POTATO database; nothing is uploaded.")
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
