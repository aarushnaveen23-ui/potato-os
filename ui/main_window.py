from __future__ import annotations
import logging
import re
from datetime import datetime,timezone
from pathlib import Path
from PySide6.QtCore import QThread,Signal,QTimer,QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import QMainWindow,QWidget,QVBoxLayout,QHBoxLayout,QLabel,QPushButton,QStackedWidget,QMessageBox,QInputDialog,QDialog,QPlainTextEdit,QSystemTrayIcon,QStyle
from brain.agent import PotatoAgent
from brain.gemini_client import GeminiClient,GeminiError
from services.local_workspace import LibraryService,ProjectService
from ui.workspace_panels import GeminiSettingsPanel,LibraryPanel,ProjectsPanel
from core.config import AppConfig
from core.paths import AppPaths
from data.database import Database
from data.repositories import ConversationRepository
from data.settings_store import SettingsStore
from hands.file_manager import FileManager
from hands.pc_controller import PCController
from hands.notifications import NotificationService
from memory.conversation_memory import ConversationMemory
from models.commands import ActionType,PCAction
from perception.system_info import get_device_summary
from safety.audit import AuditLog
from safety.policy import SafetyPolicy
from services.credential_store import CredentialStore
from services.reminder_service import ReminderService
from ui.panels import HomePanel,ControlsPanel,FileManagerPanel,RemindersPanel
from ui.chat_panel import AssistantPanel
from voice.manager import VoiceManager

class TaskThread(QThread):
    completed=Signal(object)
    failed=Signal(str)
    def __init__(self,function):
        super().__init__(); self.function=function
    def run(self):
        try: self.completed.emit(self.function())
        except Exception as exc: self.failed.emit(str(exc))

class MainWindow(QMainWindow):
    def __init__(self,username:str,paths:AppPaths,database:Database,logger:logging.Logger):
        super().__init__()
        self.username=username; self.paths=paths; self.db=database; self.logger=logger
        self.config=AppConfig.from_environment(); self.settings=SettingsStore(database)
        self.credentials=CredentialStore(); self.audit=AuditLog(database)
        self.policy=SafetyPolicy(); self.pc=PCController(self.policy)
        self.file_manager=FileManager(self.config.max_file_bytes)
        self.repository=ConversationRepository(database,username)
        self.memory=ConversationMemory(self.repository)
        self.library_service=LibraryService(database,username)
        self.project_service=ProjectService(database,username)
        self.reminder_service=ReminderService(database,username)
        self.voice=VoiceManager(); self.voice_active=False; self.workers=set()
        self.setWindowTitle("POTATO OS"); self.resize(1240,790); self.setMinimumSize(980,640)
        self.setWindowIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_ComputerIcon))
        central=QWidget(); self.setCentralWidget(central)
        outer=QVBoxLayout(central); outer.setContentsMargins(0,0,0,0); outer.setSpacing(0)
        top=QWidget(); top.setObjectName("TopBar"); top_layout=QHBoxLayout(top); top_layout.setContentsMargins(18,8,18,8)
        brand=QLabel("🥔  POTATO OS"); brand.setStyleSheet("font-size:16px;font-weight:800")
        top_layout.addWidget(brand); top_layout.addStretch()
        self.connection_status=QLabel("Gemini AI · API"); self.connection_status.setObjectName("Muted")
        top_layout.addWidget(self.connection_status); top_layout.addSpacing(16); top_layout.addWidget(QLabel("👤 "+username))
        outer.addWidget(top)
        self.stack=QStackedWidget(); outer.addWidget(self.stack,1)
        self.home=HomePanel(username); self.assistant=AssistantPanel(); self.controls=ControlsPanel()
        self.files=FileManagerPanel(); self.settings_panel=GeminiSettingsPanel(); self.reminders=RemindersPanel()
        self.library=LibraryPanel(); self.projects=ProjectsPanel()
        self.pages={"home":self.home,"assistant":self.assistant,"controls":self.controls,
                    "files":self.files,"library":self.library,"projects":self.projects,
                    "settings":self.settings_panel,"reminders":self.reminders}
        for panel in self.pages.values(): self.stack.addWidget(panel)
        bottom=QWidget(); bottom.setObjectName("TaskBar"); bar=QHBoxLayout(bottom); bar.setContentsMargins(12,7,12,7)
        for page,label in (("home","🥔 Home"),("assistant","✨ AI / Voice"),("files","📁 Files"),
                           ("library","📚 Library"),("projects","🧰 Projects"),
                           ("controls","🖥️ Controls"),("reminders","🔔 Reminders"),("settings","⚙️ Settings")):
            button=QPushButton(label); button.clicked.connect(lambda checked=False,p=page:self.navigate(p)); bar.addWidget(button)
        bar.addStretch(); self.clock=QLabel(""); bar.addWidget(self.clock); outer.addWidget(bottom)
        self.home.navigate.connect(self.navigate)
        self.assistant.send_message.connect(self.process_user_text)
        self.assistant.new_chat_requested.connect(self.new_chat)
        self.assistant.conversation_selected.connect(self.open_conversation)
        self.assistant.pin_requested.connect(self.pin_conversation)
        self.assistant.open_library_requested.connect(lambda:self.navigate("library"))
        self.assistant.open_projects_requested.connect(lambda:self.navigate("projects"))
        self.assistant.voice_toggled.connect(self.toggle_voice)
        self.controls.action_requested.connect(self.handle_control_button)
        self.files.folder_selected.connect(self.select_workspace)
        self.files.open_file.connect(self.open_file)
        self.files.preview_selected.connect(self.preview_file)
        self.files.analyze_file.connect(self.analyze_file)
        self.settings_panel.save_key.connect(self.save_gemini_settings)
        self.settings_panel.test_key.connect(self.test_gemini_settings)
        self.settings_panel.remove_key_requested.connect(self.remove_gemini_key)
        self.reminders.create_reminder.connect(self.add_reminder)
        self.library.index_folder_requested.connect(self.index_library_folder)
        self.library.search_requested.connect(self.search_library)
        self.library.open_item_requested.connect(self.open_library_item)
        self.projects.create_project_requested.connect(self.create_project)
        self.projects.open_project_requested.connect(self.open_project)
        self.voice.audio_ready.connect(self.handle_voice_audio)
        self.voice.status.connect(self.assistant.set_voice_status)
        self.voice.speech_finished.connect(self.on_voice_speech_finished)
        self.voice.error.connect(self.on_voice_error)
        self.settings_panel.model.setText(self.settings.model)
        self.timer=QTimer(self); self.timer.timeout.connect(self.update_clock); self.timer.start(1000)
        self.reminder_timer=QTimer(self); self.reminder_timer.timeout.connect(self.check_reminders); self.reminder_timer.start(15000)
        self.tray=None
        if QSystemTrayIcon.isSystemTrayAvailable():
            self.tray=QSystemTrayIcon(self.style().standardIcon(QStyle.StandardPixmap.SP_ComputerIcon),self)
            self.tray.setToolTip("POTATO OS"); self.tray.show()
        self.notifications=NotificationService(self.tray)
        self.update_clock(); self.update_key_status(); self.reload_reminders()
        self.refresh_conversations()
        recent=self.repository.list_for_user(1)
        if recent:
            try:
                messages=self.repository.switch(int(recent[0]["id"]))
                self.assistant.load_messages(messages)
                self.refresh_conversations(self.repository.active_id)
            except Exception:
                self.logger.exception("Could not restore the latest conversation")
        self.navigate("home")

    def pin_conversation(self,conversation_id,pinned):
        try:
            self.repository.pin(conversation_id,pinned)
            self.refresh_conversations(conversation_id)
        except Exception as exc: self.show_error(exc)

    def refresh_conversations(self, selected_id=None):
        current=self.repository.active_id if selected_id is None else selected_id
        self.assistant.set_conversations(self.repository.list_for_user(),current)

    def new_chat(self):
        self.repository.active_id=None
        self.assistant.clear_messages()
        self.refresh_conversations(None)
        self.navigate("assistant")

    def open_conversation(self,conversation_id):
        try:
            messages=self.repository.switch(int(conversation_id))
            self.assistant.load_messages(messages)
            self.refresh_conversations(self.repository.active_id)
            self.navigate("assistant")
        except Exception as exc:
            self.show_error(f"Could not open this conversation: {exc}")

    def update_clock(self):
        now=datetime.now()
        self.clock.setText(now.strftime("%a · %d %b · %I:%M:%S %p"))
        self.home.clock.setText(now.strftime("%I:%M %p"))

    def navigate(self,page):
        panel=self.pages.get(page)
        if panel is None: return
        self.stack.setCurrentWidget(panel)
        if page=="files": self.refresh_files()
        if page=="library": self.refresh_library()
        if page=="projects": self.refresh_projects()
        if page=="settings":
            self.settings_panel.model.setText(self.settings.model)
        if page=="reminders": self.reload_reminders()

    def start_task(self,function,success,failure=None):
        worker=TaskThread(function); self.workers.add(worker)
        def done(value):
            self.workers.discard(worker); success(value)
        def failed(message):
            self.workers.discard(worker); self.logger.warning("Background task failed: %s",message)
            if failure: failure(message)
            else: self.show_error(message)
        worker.completed.connect(done); worker.failed.connect(failed); worker.finished.connect(worker.deleteLater)
        worker.start(); return worker

    def show_error(self,message):
        QMessageBox.warning(self,"POTATO OS",str(message)[:1200])

    def make_gemini_client(self,unsaved_key="",model=None):
        key=str(unsaved_key).strip() or self.credentials.get_gemini_key(self.username)
        if not key: raise GeminiError("No Gemini API key saved. Open Settings and add your key.")
        return GeminiClient(key,model or self.settings.model,self.config.timeout)

    def update_key_status(self):
        try: has_key=bool(self.credentials.get_gemini_key(self.username))
        except Exception: has_key=False
        self.settings_panel.key_status.setText("Gemini key saved in Windows credential vault." if has_key else "Gemini API key not saved yet.")
        self.connection_status.setText("Gemini brain · "+self.settings.model+
                                        (" · API key saved" if has_key else " · API key not configured"))

    def save_gemini_settings(self,api_key,model):
        try:
            self.settings.set_model(model or self.config.model)
            if api_key.strip():
                self.credentials.save_gemini_key(self.username,api_key)
            self.settings_panel.key.clear()
            self.settings_panel.result.setText("Gemini settings saved. The API key is stored in the Windows Credential Vault.")
            self.settings_panel.result.setStyleSheet("color:#367447")
            self.update_key_status()
            self.audit.record(self.username,"settings.saved","Gemini brain settings updated")
        except Exception as exc:
            self.settings_panel.result.setText(str(exc))
            self.settings_panel.result.setStyleSheet("color:#a4472e")

    def remove_gemini_key(self):
        try:
            self.credentials.delete_gemini_key(self.username)
            self.settings_panel.key.clear()
            self.settings_panel.result.setText("Saved Gemini key removed from the Windows Credential Vault.")
            self.update_key_status()
        except Exception as exc:
            self.settings_panel.result.setText(str(exc))

    def test_gemini_settings(self,api_key,model):
        self.settings_panel.result.setText("Testing Gemini connection...")
        try:
            self.settings.set_model(model or self.config.model)
            client=self.make_gemini_client(api_key,model or self.config.model)
            self.start_task(client.test_connection,lambda result:self._test_complete(result,api_key),
                            lambda error:self.settings_panel.result.setText(error))
        except Exception as exc: self.settings_panel.result.setText(str(exc))

    def _test_complete(self,result,unsaved_key):
        self.settings_panel.result.setText(str(result)+(" · Save the key to keep it." if unsaved_key.strip() else ""))
        self.settings_panel.result.setStyleSheet("color:#367447")

    def make_agent(self):
        return PotatoAgent(self.make_gemini_client())

    def process_user_text(self,text,from_voice=False):
        value=str(text or "").strip()
        if not value: return
        previous_id=self.repository.active_id
        self.assistant.add_message("user",value); self.memory.remember("user",value)
        conversation_id=self.repository.active_id
        if previous_id!=conversation_id:
            self.refresh_conversations(conversation_id)
        action=PotatoAgent.route_pc_command(value)
        if action:
            self.handle_action(action,from_voice)
            return
        library_match=re.fullmatch(r"(?:search|find)\s+(?:my\s+)?(?:private\s+)?(?:library|files?)\s+(?:for\s+)?(.+)",value,re.IGNORECASE)
        if library_match:
            query=library_match.group(1).strip()
            self.navigate("library")
            self.library.search.setText(query)
            self.search_library(query)
            self.on_brain_answer(f"Searching your approved Private Library folders for: {query}",from_voice,conversation_id)
            return
        project_match=re.fullmatch(r"open\s+(?:my\s+)?project\s+(.+)",value,re.IGNORECASE)
        if project_match:
            requested=project_match.group(1).strip().casefold()
            matches=[p for p in self.project_service.list_projects() if p["name"].casefold()==requested]
            if len(matches)==1:
                self.open_project(matches[0]["id"])
                self.on_brain_answer(f"Opened project: {matches[0]['name']}",from_voice,conversation_id)
            else:
                self.navigate("projects")
                reply=("I could not find an exact project name. Your local projects are shown in the Projects panel."
                       if not matches else "More than one project matched. Please select one in the Projects panel.")
                self.on_brain_answer(reply,from_voice,conversation_id)
            return
        file_match=re.fullmatch(r"open\s+(?:my\s+)?(?:private\s+)?file\s+(.+)",value,re.IGNORECASE)
        if file_match:
            requested=file_match.group(1).strip().casefold()
            matches=[item for item in self.library_service.search(requested,limit=50)
                     if item["display_name"].casefold()==requested]
            if len(matches)==1:
                self.open_library_item(matches[0]["id"])
                reply=f"Found {matches[0]['display_name']} in your approved Library. Confirm the open dialog to launch it."
            else:
                self.navigate("library")
                self.library.search.setText(requested)
                self.search_library(requested)
                reply=("I couldn't find an exact file name in your Private Library. Choose a matching result in the Library panel."
                       if not matches else "Several files have that name. Choose the correct one in the Library panel.")
            self.on_brain_answer(reply,from_voice,conversation_id)
            return
        try:
            agent=self.make_agent()
            history=self.memory.history_for_gemini()
            device=get_device_summary()
            local_context=self.library_service.context_for_query(value)
            approved_context=""
            if local_context:
                sources=re.findall(r"\[Private local source: ([^\]]+)\]",local_context)
                source_list="\n".join(sources[:4])
                choice=QMessageBox.question(
                    self,"Share selected file excerpts with Gemini?",
                    "POTATO found relevant text in your approved Private Library.\n\n"
                    "To use it for this answer, matching excerpts will be sent to Google Gemini API. "
                    "Continue?\n\n"+source_list,
                    QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No,
                    QMessageBox.StandardButton.No)
                if choice==QMessageBox.StandardButton.Yes:
                    approved_context=local_context
            self.assistant.set_voice_status("Gemini is thinking...")
            self.start_task(lambda:agent.respond(history,device,approved_context),
                            lambda answer:self.on_brain_answer(answer,from_voice,conversation_id),
                            lambda error:self.on_brain_error(error,from_voice,conversation_id))
        except Exception as exc:
            self.on_brain_error(str(exc),from_voice,conversation_id)

    def on_brain_answer(self,answer,from_voice,conversation_id=None):
        content=str(answer)
        cid=conversation_id if conversation_id is not None else self.repository.active_id
        if cid is not None:
            self.repository.add_to(cid,"model",content)
        else:
            self.memory.remember("model",content)
        if cid==self.repository.active_id:
            self.assistant.add_message("assistant",content)
            self.refresh_conversations(cid)
        self.assistant.set_voice_status("Gemini replied.")
        if from_voice or self.voice_active: self.voice.say(content)

    def on_brain_error(self,error,from_voice,conversation_id=None):
        message="POTATO could not answer: "+str(error)
        cid=conversation_id if conversation_id is not None else self.repository.active_id
        if cid is not None:
            self.repository.add_to(cid,"model",message)
        else:
            self.memory.remember("model",message)
        if cid==self.repository.active_id:
            self.assistant.add_message("assistant",message)
            self.refresh_conversations(cid)
        self.assistant.set_voice_status("Check Gemini Settings, API quota, or internet connection.")
        if from_voice or self.voice_active: self.voice.say(message)

    def on_gemini_error(self,error,from_voice=False,conversation_id=None):
        self.on_brain_error("Gemini request failed: "+str(error),from_voice,conversation_id)

    def on_voice_speech_finished(self):
        if self.voice_active:
            self.assistant.set_voice_status("Listening. Speak naturally, then pause.")
            self.voice.start()

    def handle_action(self,action,from_voice=False):
        if action.action_type==ActionType.OPEN_FILES:
            self.navigate("files"); reply="File Manager opened. Choose a folder to begin."
            self.assistant.add_message("assistant",reply); self.memory.remember("model",reply)
            if from_voice or self.voice_active: self.voice.say(reply)
            return
        description=action.description or action.action_type.value
        answer=QMessageBox.question(self,"Confirm PC action",
            f"Allow POTATO OS to perform this action?\n\n{description}",
            QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No,QMessageBox.StandardButton.No)
        if answer!=QMessageBox.StandardButton.Yes:
            reply="Okay, I did not run that action."
            self.assistant.add_message("assistant",reply); self.memory.remember("model",reply)
            self.audit.record(self.username,"pc.action.cancelled",description)
            if from_voice or self.voice_active: self.voice.say(reply)
            return
        try:
            result=self.pc.execute(action)
            self.assistant.add_message("assistant",result); self.memory.remember("model",result)
            self.audit.record(self.username,"pc.action",description)
            if from_voice or self.voice_active: self.voice.say(result)
        except Exception as exc: self.on_brain_error(str(exc),from_voice)

    def handle_control_button(self,name):
        if name=="lock": action=PCAction(ActionType.LOCK_PC,description="Lock this Windows session")
        elif name.startswith("app:"):
            target=name.split(":",1)[1]; action=PCAction(ActionType.OPEN_APP,target, f"Open {target}")
        elif name.startswith("setting:"):
            target=name.split(":",1)[1]; action=PCAction(ActionType.OPEN_SETTINGS,target, f"Open {target} settings")
        else: return
        self.handle_action(action)

    def toggle_voice(self,active):
        self.voice_active=bool(active)
        if active:
            self.navigate("assistant"); self.assistant.set_voice_status("Starting microphone..."); self.voice.start()
        else:
            self.voice.stop(); self.assistant.set_voice_status("Voice chat stopped.")

    def on_voice_error(self,message):
        self.assistant.set_voice_status(message); self.assistant.set_voice_active(False)
        self.voice_active=False; self.show_error(message)

    def handle_voice_audio(self,audio):
        if self.voice_active:
            self.voice.pause_capture()
        self.assistant.set_voice_status("Sending audio to Gemini for transcription...")
        try:
            client=self.make_gemini_client()
            self.start_task(lambda:client.transcribe_audio(audio),
                            lambda transcript:self.on_voice_transcript(transcript),
                            lambda error:self.on_gemini_error(error,True))
        except Exception as exc: self.on_gemini_error(str(exc),True)

    def on_voice_transcript(self,transcript):
        text=str(transcript).strip()
        if text:
            self.assistant.set_voice_status("Heard: "+text[:100])
            self.process_user_text(text,True)
        else:
            self.assistant.set_voice_status("I didn't catch that. Listening again...")
            if self.voice_active: self.voice.start()

    def select_workspace(self,folder):
        try:
            self.file_manager.choose_root(folder); self.files.current_path=str(self.file_manager.root)
            self.refresh_files(); self.audit.record(self.username,"files.workspace",str(self.file_manager.root))
        except Exception as exc: self.show_error(exc)

    def refresh_files(self):
        if not self.file_manager.root:
            self.files.path_label.setText("Choose a folder to view files."); self.files.list.clear(); return
        try:
            current=self.file_manager.resolve(self.files.current_path or self.file_manager.root)
            self.files.set_entries(current,self.file_manager.list_entries(current))
        except Exception as exc: self.show_error(exc)

    def open_file(self,path):
        try:
            target=self.file_manager.resolve(path)
            if target.is_dir():
                self.files.current_path=str(target); self.refresh_files(); return
            if not target.is_file(): raise FileNotFoundError("That item is not a file.")
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(target)))
            self.audit.record(self.username,"files.open",target.name)
        except Exception as exc: self.show_error(exc)

    def create_folder(self,name):
        try: self.file_manager.create_folder(name,self.files.current_path); self.refresh_files()
        except Exception as exc: self.show_error(exc)

    def create_text_file(self,name):
        try: self.file_manager.create_text_file(name,"",self.files.current_path); self.refresh_files()
        except Exception as exc: self.show_error(exc)

    def preview_file(self,path):
        try:
            content=self.file_manager.read_text(path); dialog=QDialog(self); dialog.setWindowTitle(Path(path).name); dialog.resize(780,560)
            layout=QVBoxLayout(dialog); preview=QPlainTextEdit(); preview.setReadOnly(True); preview.setPlainText(content)
            layout.addWidget(preview); close=QPushButton("Close"); close.clicked.connect(dialog.accept); layout.addWidget(close); dialog.exec()
        except Exception as exc: self.show_error(exc)

    def analyze_file(self,path):
        try:
            filename=Path(path).name; content=self.file_manager.read_text(path)
            question,ok=QInputDialog.getText(self,"Ask POTATO about file","What should POTATO explain?")
            if not ok: return
            choice=QMessageBox.question(
                self,"Send selected file to Gemini?",
                "The selected file's text will be sent to Google Gemini API for analysis. Continue?",
                QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No)
            if choice!=QMessageBox.StandardButton.Yes:
                return
            brain=self.make_agent()
            self.navigate("assistant")
            prompt=f"Please analyze {filename}: {question}"
            previous_id=self.repository.active_id
            self.assistant.add_message("user",prompt)
            self.memory.remember("user",prompt)
            conversation_id=self.repository.active_id
            if previous_id!=conversation_id: self.refresh_conversations(conversation_id)
            self.start_task(lambda:brain.inspect_file(filename,content,question or "Summarize this file."),
                            lambda answer:self.on_brain_answer(answer,False,conversation_id),
                            lambda error:self.on_brain_error(error,False,conversation_id))
        except Exception as exc: self.show_error(exc)

    def refresh_library(self):
        try: self.library.set_items(self.library_service.list_items())
        except Exception as exc: self.logger.warning("Could not load Library: %s",exc)

    def index_library_folder(self,folder):
        self.library.status.setText("Indexing selected folder locally…")
        self.start_task(lambda:self.library_service.index_folder(folder),
                        lambda result:self._library_indexed(result),
                        lambda error:self.library.status.setText("Library indexing failed: "+error))

    def _library_indexed(self,result):
        self.library.status.setText(f"Indexed {result['indexed']} text files from {result['root']}"
                                    +(" · file limit reached" if result["limit_reached"] else ""))
        self.refresh_library()

    def search_library(self,query):
        if not query:
            self.refresh_library()
            return
        self.library.status.setText("Searching local Library…")
        self.start_task(lambda:self.library_service.search(query),
                        lambda items:self._library_search_done(items,query),
                        lambda error:self.library.status.setText("Search failed: "+error))

    def _library_search_done(self,items,query):
        self.library.set_items(items)
        self.library.status.setText(f"{len(items)} local results for: {query}")

    def open_library_item(self,item_id):
        try:
            path,_=self.library_service.resolve_item(item_id)
            answer=QMessageBox.question(self,"Open private Library file",
                f"Open this local file in its Windows application?\\n\\n{path}",
                QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No,
                QMessageBox.StandardButton.No)
            if answer!=QMessageBox.StandardButton.Yes: return
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(path)))
            self.audit.record(self.username,"library.open",str(path))
        except Exception as exc: self.show_error(exc)

    def refresh_projects(self):
        try: self.projects.set_projects(self.project_service.list_projects())
        except Exception as exc: self.logger.warning("Could not load projects: %s",exc)

    def create_project(self,name,project_type):
        try:
            project=self.project_service.create(name,project_type)
            self.refresh_projects()
            self.projects.status.setText(f"Created {project['name']} at {project['path']}")
            self.audit.record(self.username,"project.created",project["name"])
        except Exception as exc: self.show_error(exc)

    def open_project(self,project_id):
        try:
            project=self.project_service.get(project_id)
            self.file_manager.choose_root(project["path"])
            self.files.current_path=str(self.file_manager.root)
            self.files.root_path=str(self.file_manager.root)
            self.navigate("files")
            self.audit.record(self.username,"project.open",project["name"])
            self.start_task(
                lambda:self.library_service.index_folder(project["path"]),
                lambda result:self._project_indexed(result),
                lambda error:self.logger.warning("Project Library index failed: %s",error)
            )
        except Exception as exc: self.show_error(exc)

    def _project_indexed(self,result):
        self.library.status.setText(f"Project added to local coding context: {result['indexed']} files")
        self.refresh_library()

    def add_reminder(self,text,due_at):
        try:
            due=datetime.fromisoformat(due_at)
            if due.tzinfo is None: due=due.astimezone()
            due=due.astimezone(timezone.utc)
            if due<=datetime.now(timezone.utc): raise ValueError("Choose a time in the future.")
            self.reminder_service.add(text,due.isoformat())
            self.reload_reminders(); self.audit.record(self.username,"reminder.added",str(text)[:120])
        except Exception as exc: self.show_error(exc)

    def reload_reminders(self):
        try: self.reminders.set_reminders(self.reminder_service.pending())
        except Exception as exc: self.logger.warning("Could not load reminders: %s",exc)

    def check_reminders(self):
        try:
            for reminder in self.reminder_service.due():
                text=str(reminder["text"])
                self.notifications.show("POTATO reminder",text)
                self.audit.record(self.username,"reminder.fired",text)
            self.reload_reminders()
        except Exception:
            self.logger.exception("Reminder check failed")

    def closeEvent(self,event):
        try: self.voice.stop()
        except Exception: self.logger.exception("Voice shutdown failed")
        if self.tray: self.tray.hide()
        super().closeEvent(event)
