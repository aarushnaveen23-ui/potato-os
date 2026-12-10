from PySide6.QtCore import Qt,Signal,QDateTime
from PySide6.QtWidgets import (
    QWidget,QVBoxLayout,QHBoxLayout,QGridLayout,QLabel,QPushButton,QPlainTextEdit,
    QLineEdit,QListWidget,QListWidgetItem,QFileDialog,QInputDialog,QFrame,QDateTimeEdit
)


class HomePanel(QWidget):
    navigate=Signal(str)
    def __init__(self,username):
        super().__init__()
        root=QVBoxLayout(self); root.setContentsMargins(24,20,24,20); root.setSpacing(16)
        row=QHBoxLayout()
        title=QLabel(f"Hey, {username}!"); title.setStyleSheet("font-size:26px;font-weight:700")
        row.addWidget(title); row.addStretch()
        self.clock=QLabel(""); self.clock.setStyleSheet("font-size:20px;font-weight:700")
        row.addWidget(self.clock); root.addLayout(row)
        intro=QLabel("Your potato-powered desktop is ready. Choose what you want to do.")
        intro.setObjectName("Muted"); root.addWidget(intro)
        grid=QGridLayout(); grid.setSpacing(13)
        cards=[
            ("✨","Potato AI","assistant"),("🎙️","Voice Chat","assistant"),
            ("📁","File Manager","files"),("🚀","App Launcher","launcher"),
            ("🖥️","PC Controls","controls"),("🔔","Reminders","reminders"),
            ("⚙️","Settings","settings"),
        ]
        for i,(icon,label,page) in enumerate(cards):
            button=QPushButton(f"{icon}\n{label}\nOpen")
            button.setMinimumHeight(100)
            button.setStyleSheet("font-size:15px;font-weight:600;text-align:left;padding:16px")
            button.clicked.connect(lambda checked=False,p=page:self.navigate.emit(p))
            grid.addWidget(button,i//3,i%3)
        root.addLayout(grid)
        note=QFrame(); note.setObjectName("Card")
        note_layout=QVBoxLayout(note)
        note_layout.addWidget(QLabel("Quick tips"))
        note_layout.addWidget(QLabel("Try: “Open Notepad”, “Show sound settings”, “Lock my PC”, or “Open file manager”.\nPC actions ask before running."))
        root.addWidget(note)


class AssistantPanel(QWidget):
    send_message=Signal(str)
    voice_toggled=Signal(bool)
    def __init__(self):
        super().__init__()
        layout=QVBoxLayout(self)
        heading=QLabel("Potato AI"); heading.setStyleSheet("font-size:22px;font-weight:700")
        layout.addWidget(heading)
        hint=QLabel("Gemini-powered chat. Type a message or start voice listening.")
        hint.setObjectName("Muted"); layout.addWidget(hint)
        self.chat=QPlainTextEdit(); self.chat.setReadOnly(True); self.chat.setPlaceholderText("Your conversation will appear here.")
        layout.addWidget(self.chat,1)
        row=QHBoxLayout()
        self.input=QLineEdit(); self.input.setPlaceholderText("Message POTATO...")
        self.input.returnPressed.connect(self.submit)
        send=QPushButton("Send"); send.setObjectName("Primary"); send.clicked.connect(self.submit)
        row.addWidget(self.input,1); row.addWidget(send); layout.addLayout(row)
        bottom=QHBoxLayout()
        self.voice_button=QPushButton("🎙️ Start voice chat")
        self.voice_button.setCheckable(True); self.voice_button.toggled.connect(self.voice_toggled.emit)
        bottom.addWidget(self.voice_button)
        self.status=QLabel("Voice chat is off."); self.status.setObjectName("Muted"); bottom.addWidget(self.status,1)
        clear=QPushButton("New chat"); clear.clicked.connect(self.clear_chat); bottom.addWidget(clear)
        layout.addLayout(bottom)
    def submit(self):
        text=self.input.text().strip()
        if text:
            self.input.clear(); self.send_message.emit(text)
    def add_message(self,role,text):
        label="You" if role=="user" else "POTATO"
        self.chat.appendPlainText(f"{label}:\n{str(text)}\n")
        bar=self.chat.verticalScrollBar(); bar.setValue(bar.maximum())
    def clear_chat(self): self.chat.clear()
    def set_voice_status(self,text): self.status.setText(str(text))
    def set_voice_active(self,active):
        self.voice_button.blockSignals(True); self.voice_button.setChecked(active)
        self.voice_button.setText("⏹ Stop voice chat" if active else "🎙️ Start voice chat")
        self.voice_button.blockSignals(False)


class ControlsPanel(QWidget):
    action_requested=Signal(str)
    def __init__(self):
        super().__init__()
        root=QVBoxLayout(self)
        title=QLabel("PC Controls"); title.setStyleSheet("font-size:22px;font-weight:700")
        root.addWidget(title)
        desc=QLabel("Approved Windows shortcuts. Confirm before an action is performed.")
        desc.setObjectName("Muted"); root.addWidget(desc)
        grid=QGridLayout(); grid.setSpacing(10)
        entries=[
            ("📝 Notepad","app:notepad"),("🧮 Calculator","app:calculator"),
            ("📁 File Explorer","app:file explorer"),("🌐 Chrome","app:chrome"),
            ("🌊 Edge","app:edge"),("🎨 Paint","app:paint"),
            ("📊 Task Manager","app:task manager"),("🔊 Sound settings","setting:sound"),
            ("🖥️ Display settings","setting:display"),("📶 Wi-Fi / Network","setting:network"),
            ("ᛒ Bluetooth","setting:bluetooth"),("🔔 Notifications","setting:notifications"),
            ("🎨 Personalization","setting:personalization"),("⬆️ Windows Update","setting:windows update"),
            ("ℹ️ System info","setting:system"),("🔒 Lock PC","lock"),
        ]
        for i,(label,action) in enumerate(entries):
            button=QPushButton(label); button.setMinimumHeight(55)
            button.clicked.connect(lambda checked=False,a=action:self.action_requested.emit(a))
            grid.addWidget(button,i//3,i%3)
        root.addLayout(grid); root.addStretch()


class FileManagerPanel(QWidget):
    folder_selected=Signal(str)
    open_file=Signal(str)
    preview_selected=Signal(str)
    analyze_file=Signal(str)
    def __init__(self):
        super().__init__()
        self.root_path=None; self.current_path=None
        layout=QVBoxLayout(self)
        title=QLabel("AI File Manager"); title.setStyleSheet("font-size:22px;font-weight:700")
        layout.addWidget(title)
        desc=QLabel("Select one folder to work in. This panel cannot access files outside it.")
        desc.setObjectName("Muted"); layout.addWidget(desc)
        row=QHBoxLayout()
        choose=QPushButton("Choose folder"); choose.clicked.connect(self.choose_folder)
        up=QPushButton("Up one level"); up.clicked.connect(self.go_up)
        folder=QPushButton("New folder"); folder.clicked.connect(self.new_folder)
        newfile=QPushButton("New text file"); newfile.clicked.connect(self.new_file)
        row.addWidget(choose); row.addWidget(up); row.addWidget(folder); row.addWidget(newfile); row.addStretch()
        layout.addLayout(row)
        self.path_label=QLabel("No folder selected"); self.path_label.setObjectName("Muted")
        layout.addWidget(self.path_label)
        self.list=QListWidget(); self.list.itemDoubleClicked.connect(self.open_item); layout.addWidget(self.list,1)
        bottom=QHBoxLayout()
        preview=QPushButton("Preview selected"); preview.clicked.connect(self.preview_file)
        open_button=QPushButton("Open selected"); open_button.clicked.connect(self.open_selected)
        ask=QPushButton("Ask Gemini about file"); ask.setObjectName("Primary"); ask.clicked.connect(self.ask_about_file)
        bottom.addWidget(preview); bottom.addWidget(open_button); bottom.addWidget(ask); layout.addLayout(bottom)
    def choose_folder(self):
        folder=QFileDialog.getExistingDirectory(self,"Choose a workspace folder")
        if folder:
            self.root_path=folder; self.current_path=folder
            self.folder_selected.emit(folder)
    def refresh_requested(self):
        win=self.window()
        if hasattr(win,"refresh_files"): win.refresh_files()
    def set_entries(self,current,entries):
        self.current_path=str(current); self.path_label.setText(self.current_path); self.list.clear()
        for entry in entries:
            icon="📁 " if entry.is_directory else "📄 "
            item=QListWidgetItem(icon+entry.name)
            item.setData(Qt.ItemDataRole.UserRole,entry.path)
            item.setData(Qt.ItemDataRole.UserRole+1,entry.is_directory)
            self.list.addItem(item)
    def selected_path(self):
        item=self.list.currentItem()
        return item.data(Qt.ItemDataRole.UserRole) if item else None
    def selected_is_dir(self):
        item=self.list.currentItem()
        return bool(item.data(Qt.ItemDataRole.UserRole+1)) if item else False
    def open_item(self,item):
        path=item.data(Qt.ItemDataRole.UserRole)
        if item.data(Qt.ItemDataRole.UserRole+1):
            self.current_path=path; self.refresh_requested()
        else: self.open_file.emit(path)
    def open_selected(self):
        path=self.selected_path()
        if path and not self.selected_is_dir(): self.open_file.emit(path)
    def go_up(self):
        if not self.current_path or self.current_path==self.root_path: return
        from pathlib import Path
        parent=str(Path(self.current_path).parent)
        if parent==self.root_path or self.root_path in Path(parent).parents:
            self.current_path=parent; self.refresh_requested()
    def new_folder(self):
        name,ok=QInputDialog.getText(self,"New folder","Folder name:")
        if ok and name.strip(): self.window().create_folder(name.strip())
    def new_file(self):
        name,ok=QInputDialog.getText(self,"New text file","File name:")
        if ok and name.strip(): self.window().create_text_file(name.strip())
    def preview_file(self):
        path=self.selected_path()
        if path and not self.selected_is_dir(): self.preview_selected.emit(path)
    def ask_about_file(self):
        path=self.selected_path()
        if path and not self.selected_is_dir(): self.analyze_file.emit(path)


class SettingsPanel(QWidget):
    save_key=Signal(str,str)
    test_key=Signal(str,str)
    def __init__(self):
        super().__init__()
        root=QVBoxLayout(self)
        title=QLabel("Settings"); title.setStyleSheet("font-size:22px;font-weight:700")
        root.addWidget(title)
        root.addWidget(QLabel("POTATO OS uses Gemini only. Your key is saved in the Windows credential vault."))
        self.model=QLineEdit("gemini-2.5-flash"); self.model.setPlaceholderText("Gemini model ID")
        root.addWidget(QLabel("Gemini model")); root.addWidget(self.model)
        self.key=QLineEdit(); self.key.setEchoMode(QLineEdit.EchoMode.Password)
        self.key.setPlaceholderText("Paste Gemini API key to save or replace it")
        root.addWidget(QLabel("Gemini API key")); root.addWidget(self.key)
        row=QHBoxLayout()
        save=QPushButton("Save key and model"); save.setObjectName("Primary"); save.clicked.connect(self.save)
        test=QPushButton("Test Gemini connection"); test.clicked.connect(self.test)
        row.addWidget(save); row.addWidget(test); root.addLayout(row)
        self.key_status=QLabel("No API key status loaded."); self.key_status.setObjectName("Muted")
        self.result=QLabel(""); self.result.setWordWrap(True)
        root.addWidget(self.key_status); root.addWidget(self.result); root.addStretch()
        info=QLabel("Never put an API key in GitHub, source files, screenshots, or chat messages.")
        info.setObjectName("Muted"); root.addWidget(info)
    def save(self): self.save_key.emit(self.key.text(),self.model.text())
    def test(self): self.test_key.emit(self.key.text(),self.model.text())


class RemindersPanel(QWidget):
    create_reminder=Signal(str,str)
    def __init__(self):
        super().__init__()
        root=QVBoxLayout(self)
        title=QLabel("Smart Notifications & Reminders"); title.setStyleSheet("font-size:22px;font-weight:700")
        root.addWidget(title)
        root.addWidget(QLabel("Create a reminder. POTATO OS shows a desktop notification when it is due and the app is running."))
        row=QHBoxLayout()
        self.text=QLineEdit(); self.text.setPlaceholderText("What should POTATO remind you about?")
        self.when=QDateTimeEdit(QDateTime.currentDateTime().addSecs(600))
        self.when.setCalendarPopup(True); self.when.setDisplayFormat("dd MMM yyyy · hh:mm AP")
        add=QPushButton("Add reminder"); add.setObjectName("Primary"); add.clicked.connect(self.submit)
        row.addWidget(self.text,2); row.addWidget(self.when,1); row.addWidget(add)
        root.addLayout(row)
        self.list=QListWidget(); root.addWidget(self.list,1)
    def submit(self):
        text=self.text.text().strip()
        if not text: return
        due=self.when.dateTime().toPython().astimezone().isoformat()
        self.create_reminder.emit(text,due)
        self.text.clear()
    def set_reminders(self,items):
        self.list.clear()
        for item in items:
            due=str(item["due_at"]).replace("T"," ")[:16]
            self.list.addItem(f"🔔  {item['text']}   ·   {due}")
