from PySide6.QtCore import QObject,Signal
from voice.capture import VoiceListener
from voice.speech import SpeechEngine

class VoiceManager(QObject):
    audio_ready=Signal(bytes)
    status=Signal(str)
    error=Signal(str)
    speech_finished=Signal()
    def __init__(self):
        super().__init__()
        self.listener=None
        self.speech=SpeechEngine()
        self.speech.finished.connect(self.speech_finished.emit)
    def start(self):
        if self.listener and self.listener.isRunning(): return
        self.listener=VoiceListener()
        self.listener.audio_ready.connect(self.audio_ready.emit)
        self.listener.status.connect(self.status.emit)
        self.listener.failed.connect(self.error.emit)
        self.listener.start()
    def pause_capture(self):
        listener=self.listener
        self.listener=None
        if listener:
            listener.stop()
    def stop(self):
        self.pause_capture()
        self.speech.stop()
    def say(self,text):
        self.speech.speak(text)
