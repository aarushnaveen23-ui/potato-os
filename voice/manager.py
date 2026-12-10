from PySide6.QtCore import QObject,Signal
from voice.capture import VoiceListener
from voice.speech import SpeechEngine

class VoiceManager(QObject):
    audio_ready=Signal(bytes)
    status=Signal(str)
    error=Signal(str)
    def __init__(self):
        super().__init__()
        self.listener=None
        self.speech=SpeechEngine()
    def start(self):
        if self.listener and self.listener.isRunning(): return
        self.listener=VoiceListener()
        self.listener.audio_ready.connect(self.audio_ready.emit)
        self.listener.status.connect(self.status.emit)
        self.listener.failed.connect(self.error.emit)
        self.listener.start()
    def stop(self):
        if self.listener:
            self.listener.stop(); self.listener=None
        self.speech.stop()
    def say(self,text): self.speech.speak(text)
