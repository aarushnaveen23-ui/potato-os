from PySide6.QtCore import Qt,Signal,QTimer
from PySide6.QtGui import QGuiApplication
from PySide6.QtWidgets import (
    QWidget,QVBoxLayout,QHBoxLayout,QLabel,QPushButton,QPlainTextEdit,
    QLineEdit,QListWidget,QListWidgetItem,QFrame,QScrollArea,QTextBrowser
)


class ChatComposer(QPlainTextEdit):
    send_requested=Signal()
    def keyPressEvent(self,event):
        if event.key()==Qt.Key.Key_Return and not (event.modifiers() & Qt.KeyboardModifier.ShiftModifier):
            self.send_requested.emit()
            return
        super().keyPressEvent(event)


class ChatMessage(QWidget):
    def __init__(self,role,text,parent=None):
        super().__init__(parent)
        is_user=role=="user"
        outer=QHBoxLayout(self)
        outer.setContentsMargins(14,8,14,8)
        outer.setSpacing(0)
        bubble=QFrame()
        bubble.setObjectName("UserBubble" if is_user else "AssistantBubble")
        bubble.setMaximumWidth(790)
        content=QVBoxLayout(bubble)
        content.setContentsMargins(16,12,16,13)
        content.setSpacing(7)

        head=QHBoxLayout()
        who=QLabel("You" if is_user else "🥔 POTATO")
        who.setObjectName("MessageAuthor")
        head.addWidget(who)
        head.addStretch()
        copy=QPushButton("Copy")
        copy.setObjectName("CopyMessage")
        copy.setCursor(Qt.CursorShape.PointingHandCursor)
        copy.clicked.connect(lambda:QGuiApplication.clipboard().setText(str(text)))
        head.addWidget(copy)
        content.addLayout(head)

        self.body=QTextBrowser()
        self.body.setObjectName("MessageBody")
        self.body.setReadOnly(True)
        self.body.setOpenLinks(False)
        self.body.setOpenExternalLinks(False)
        self.body.setFrameShape(QFrame.Shape.NoFrame)
        self.body.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.body.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.body.document().setDocumentMargin(1)
        self.body.setMarkdown(str(text))
        self.body.setMinimumHeight(40)
        self.body.setMaximumHeight(440)
        self.body.document().contentsChanged.connect(self._fit_body)
        content.addWidget(self.body)

        if is_user:
            outer.addStretch(1)
            outer.addWidget(bubble,0,Qt.AlignmentFlag.AlignRight)
        else:
            outer.addWidget(bubble,0,Qt.AlignmentFlag.AlignLeft)
            outer.addStretch(1)
        QTimer.singleShot(0,self._fit_body)

    def _fit_body(self):
        width=max(220,self.body.viewport().width()-8)
        self.body.document().setTextWidth(width)
        height=int(self.body.document().size().height()+18)
        self.body.setFixedHeight(max(42,min(440,height)))


class AssistantPanel(QWidget):
    send_message=Signal(str)
    voice_toggled=Signal(bool)
    new_chat_requested=Signal()
    conversation_selected=Signal(int)
    pin_requested=Signal(int,bool)
    open_library_requested=Signal()
    open_projects_requested=Signal()

    def __init__(self):
        super().__init__()
        root=QHBoxLayout(self)
        root.setContentsMargins(0,0,0,0)
        root.setSpacing(0)

        self.sidebar=QFrame()
        self.sidebar.setObjectName("ChatSidebar")
        self.sidebar.setFixedWidth(252)
        side=QVBoxLayout(self.sidebar)
        side.setContentsMargins(14,18,14,14)
        side.setSpacing(12)

        brand=QLabel("🥔  POTATO OS")
        brand.setObjectName("ChatBrand")
        side.addWidget(brand)
        self.new_chat_button=QPushButton("＋   New chat")
        self.new_chat_button.setObjectName("NewChatButton")
        self.new_chat_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.new_chat_button.clicked.connect(self.new_chat_requested.emit)
        side.addWidget(self.new_chat_button)
        shortcuts=QHBoxLayout()
        self.library_button=QPushButton("📚 Library")
        self.library_button.clicked.connect(self.open_library_requested.emit)
        self.projects_button=QPushButton("🧰 Projects")
        self.projects_button.clicked.connect(self.open_projects_requested.emit)
        shortcuts.addWidget(self.library_button)
        shortcuts.addWidget(self.projects_button)
        side.addLayout(shortcuts)

        self.search=QLineEdit()
        self.search.setObjectName("ChatSearch")
        self.search.setPlaceholderText("Search chats")
        self.search.textChanged.connect(self.filter_history)
        side.addWidget(self.search)

        chats_label=QLabel("PINNED & RECENT")
        chats_label.setObjectName("HistoryCaption")
        side.addWidget(chats_label)
        self.history=QListWidget()
        self.history.setObjectName("ChatHistory")
        self.history.setSpacing(3)
        self.history.itemClicked.connect(self._history_clicked)
        self.history.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.history.customContextMenuRequested.connect(self._history_menu)
        side.addWidget(self.history,1)

        side_note=QLabel("Chats are saved on this PC.")
        side_note.setObjectName("SidebarNote")
        side.addWidget(side_note)

        main=QFrame()
        main.setObjectName("ChatMain")
        area=QVBoxLayout(main)
        area.setContentsMargins(0,0,0,0)
        area.setSpacing(0)

        header=QFrame()
        header.setObjectName("ChatHeader")
        header_row=QHBoxLayout(header)
        header_row.setContentsMargins(26,16,26,14)
        heading_box=QVBoxLayout()
        heading_box.setSpacing(2)
        title=QLabel("Potato AI")
        title.setObjectName("ChatTitle")
        subtitle=QLabel("Your personal desktop assistant")
        subtitle.setObjectName("ChatSubtitle")
        heading_box.addWidget(title)
        heading_box.addWidget(subtitle)
        header_row.addLayout(heading_box)
        header_row.addStretch()
        self.status=QLabel("●  Ready · Gemini")
        self.status.setObjectName("ChatStatus")
        header_row.addWidget(self.status)
        area.addWidget(header)

        self.scroll=QScrollArea()
        self.scroll.setObjectName("ChatScroll")
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.message_host=QWidget()
        self.message_host.setObjectName("MessageHost")
        self.message_layout=QVBoxLayout(self.message_host)
        self.message_layout.setContentsMargins(22,22,22,22)
        self.message_layout.setSpacing(8)
        self.welcome=None
        self._show_welcome()
        self.message_layout.addStretch(1)
        self.scroll.setWidget(self.message_host)
        area.addWidget(self.scroll,1)

        composer_area=QFrame()
        composer_area.setObjectName("ComposerArea")
        composer_layout=QVBoxLayout(composer_area)
        composer_layout.setContentsMargins(24,10,24,16)
        composer_layout.setSpacing(7)
        composer_row=QHBoxLayout()
        composer_row.setSpacing(8)

        self.voice_button=QPushButton("🎙")
        self.voice_button.setObjectName("VoiceButton")
        self.voice_button.setToolTip("Start or stop continuous voice chat")
        self.voice_button.setCheckable(True)
        self.voice_button.setMinimumSize(48,48)
        self.voice_button.toggled.connect(self.voice_toggled.emit)
        composer_row.addWidget(self.voice_button)

        self.input=ChatComposer()
        self.input.setObjectName("ChatComposerInput")
        self.input.setPlaceholderText("Message POTATO…  (Enter to send · Shift+Enter for a new line)")
        self.input.setMinimumHeight(54)
        self.input.setMaximumHeight(116)
        self.input.send_requested.connect(self.submit)
        composer_row.addWidget(self.input,1)

        self.send_button=QPushButton("Send  ↑")
        self.send_button.setObjectName("Primary")
        self.send_button.setMinimumHeight(48)
        self.send_button.setCursor(Qt.CursorShape.PointingHandCursor)
        self.send_button.clicked.connect(self.submit)
        composer_row.addWidget(self.send_button)
        composer_layout.addLayout(composer_row)

        hint=QLabel("POTATO can make mistakes. Check important information and confirm PC actions.")
        hint.setObjectName("ComposerHint")
        hint.setAlignment(Qt.AlignmentFlag.AlignCenter)
        composer_layout.addWidget(hint)
        area.addWidget(composer_area)

        root.addWidget(self.sidebar)
        root.addWidget(main,1)
        self.setStyleSheet("""
            QFrame#ChatSidebar { background:#f4e8d4; border-right:1px solid #e7d8c0; }
            QLabel#ChatBrand { color:#543b25; font-size:15px; font-weight:800; padding:3px 2px 10px 2px; }
            QPushButton#NewChatButton { background:#fffaf1; color:#65451f; border:1px solid #e2cba7; border-radius:11px; padding:11px; text-align:left; font-weight:700; }
            QPushButton#NewChatButton:hover { background:#fff1d9; }
            QLineEdit#ChatSearch { background:#fffaf2; border:1px solid #e5d4b8; border-radius:9px; padding:9px 10px; color:#594733; }
            QLabel#HistoryCaption { color:#9b8467; font-size:9pt; font-weight:800; padding:8px 3px 1px 3px; }
            QListWidget#ChatHistory { background:transparent; border:0; padding:2px; color:#5c4a35; }
            QListWidget#ChatHistory::item { padding:10px 9px; border-radius:8px; }
            QListWidget#ChatHistory::item:hover { background:#eadcc5; }
            QListWidget#ChatHistory::item:selected { background:#e6d4b8; color:#4c341c; font-weight:700; }
            QLabel#SidebarNote { color:#9b8467; font-size:9pt; padding:8px 3px 1px 3px; }
            QFrame#ChatMain { background:#fffaf3; }
            QFrame#ChatHeader { background:#fffaf3; border-bottom:1px solid #efe3d1; }
            QLabel#ChatTitle { color:#382d22; font-size:18px; font-weight:800; }
            QLabel#ChatSubtitle { color:#95836d; font-size:9pt; }
            QLabel#ChatStatus { background:#f4eadb; color:#7c643e; border:1px solid #eadbc4; border-radius:12px; padding:6px 11px; font-size:9pt; }
            QScrollArea#ChatScroll { background:#fffaf3; border:0; }
            QWidget#MessageHost { background:#fffaf3; }
            QFrame#UserBubble { background:#f8ead5; border:1px solid #ebd8bb; border-radius:15px; }
            QFrame#AssistantBubble { background:#ffffff; border:1px solid #eee6da; border-radius:15px; }
            QLabel#MessageAuthor { color:#795d39; font-size:9pt; font-weight:800; }
            QTextBrowser#MessageBody { background:transparent; border:0; color:#3c3329; font-size:10pt; padding:0; }
            QPushButton#CopyMessage { background:transparent; border:0; color:#9a866e; padding:2px 5px; font-size:8pt; }
            QPushButton#CopyMessage:hover { color:#65451f; background:#f5ecdf; border-radius:5px; }
            QFrame#ComposerArea { background:#fffaf3; border-top:1px solid #efe3d1; }
            QPlainTextEdit#ChatComposerInput { background:#ffffff; color:#3c3329; border:1px solid #e5d7c4; border-radius:14px; padding:11px 13px; selection-background-color:#e7cda7; }
            QPlainTextEdit#ChatComposerInput:focus { border:1px solid #c18a4b; }
            QPushButton#VoiceButton { background:#f5ead8; color:#714a20; border:1px solid #e4d1b3; border-radius:13px; font-size:17px; }
            QPushButton#VoiceButton:checked { background:#d97742; color:#ffffff; border-color:#c46735; }
            QLabel#ComposerHint { color:#a08e77; font-size:8pt; }
            QLabel#WelcomeTitle { color:#493723; font-size:24px; font-weight:800; }
            QLabel#WelcomeCopy { color:#8b7962; font-size:10pt; }
            QPushButton#PromptChip { background:#fff7eb; color:#79572f; border:1px solid #e8d9c0; border-radius:12px; padding:9px 12px; }
            QPushButton#PromptChip:hover { background:#f8ead6; }
        """)

    def _show_welcome(self):
        self.welcome=QFrame()
        self.welcome.setObjectName("ChatWelcome")
        layout=QVBoxLayout(self.welcome)
        layout.setContentsMargins(16,30,16,20)
        layout.setSpacing(10)
        layout.addStretch()
        title=QLabel("What can I help with?")
        title.setObjectName("WelcomeTitle")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        copy=QLabel("Ask a question, work on a project, or tell POTATO what you need.")
        copy.setObjectName("WelcomeCopy")
        copy.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(copy)
        chips=QHBoxLayout()
        chips.addStretch()
        for label,prompt in (
            ("Help me code","Help me build or fix a coding project."),
            ("Explain a topic","Explain a topic in simple words."),
            ("Control my PC","Show me which safe PC actions you can do."),
        ):
            chip=QPushButton(label)
            chip.setObjectName("PromptChip")
            chip.clicked.connect(lambda checked=False,value=prompt:self.send_message.emit(value))
            chips.addWidget(chip)
        chips.addStretch()
        layout.addLayout(chips)
        layout.addStretch()
        self.message_layout.insertWidget(max(0,self.message_layout.count()-1),self.welcome)

    def _remove_welcome(self):
        if self.welcome is not None:
            self.message_layout.removeWidget(self.welcome)
            self.welcome.deleteLater()
            self.welcome=None

    def submit(self):
        value=self.input.toPlainText().strip()
        if not value:
            return
        self.input.clear()
        self.send_message.emit(value)

    def add_message(self,role,text):
        self._remove_welcome()
        bubble=ChatMessage(role,str(text),self.message_host)
        self.message_layout.insertWidget(max(0,self.message_layout.count()-1),bubble)
        QTimer.singleShot(30,self.scroll_to_bottom)

    def clear_messages(self):
        self.welcome=None
        while self.message_layout.count()>1:
            item=self.message_layout.takeAt(0)
            widget=item.widget()
            if widget is not None:
                widget.deleteLater()
        self._show_welcome()
        QTimer.singleShot(30,self.scroll_to_bottom)

    def load_messages(self,messages):
        self.clear_messages()
        for item in messages:
            role="user" if item.get("role")=="user" else "assistant"
            self.add_message(role,item.get("content",""))

    def set_conversations(self,items,current_id=None):
        self.history.clear()
        selected=None
        for conversation in items:
            title=str(conversation.get("title") or "New chat").strip()[:90]
            pinned=bool(conversation.get("is_pinned",0))
            item=QListWidgetItem(("📌  " if pinned else "")+title)
            item.setData(Qt.ItemDataRole.UserRole,int(conversation["id"]))
            item.setData(Qt.ItemDataRole.UserRole+1,pinned)
            item.setToolTip(str(conversation.get("created_at","")))
            self.history.addItem(item)
            if current_id is not None and int(conversation["id"])==int(current_id):
                selected=item
        if selected is not None:
            self.history.setCurrentItem(selected)
        self.filter_history(self.search.text())

    def select_conversation(self,conversation_id):
        for index in range(self.history.count()):
            item=self.history.item(index)
            if int(item.data(Qt.ItemDataRole.UserRole))==int(conversation_id):
                self.history.setCurrentItem(item)
                return

    def _history_clicked(self,item):
        value=item.data(Qt.ItemDataRole.UserRole)
        if value is not None:
            self.conversation_selected.emit(int(value))

    def _history_menu(self,point):
        item=self.history.itemAt(point)
        if item is None: return
        from PySide6.QtWidgets import QMenu
        conversation_id=item.data(Qt.ItemDataRole.UserRole)
        pinned=bool(item.data(Qt.ItemDataRole.UserRole+1))
        menu=QMenu(self)
        action=menu.addAction("Unpin chat" if pinned else "Pin chat")
        if menu.exec(self.history.mapToGlobal(point))==action:
            self.pin_requested.emit(int(conversation_id),not pinned)

    def filter_history(self,value):
        needle=str(value or "").casefold().strip()
        for index in range(self.history.count()):
            item=self.history.item(index)
            item.setHidden(bool(needle) and needle not in item.text().casefold())

    def scroll_to_bottom(self):
        bar=self.scroll.verticalScrollBar()
        bar.setValue(bar.maximum())

    def set_voice_status(self,text):
        self.status.setText("●  "+str(text))

    def set_voice_active(self,active):
        self.voice_button.blockSignals(True)
        self.voice_button.setChecked(bool(active))
        self.voice_button.setText("⏹" if active else "🎙")
        self.voice_button.setToolTip("Stop voice chat" if active else "Start continuous voice chat")
        self.voice_button.blockSignals(False)
