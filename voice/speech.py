import queue
import threading
from PySide6.QtCore import QObject,Signal

class SpeechEngine(QObject):
    """Queued local speech output; announces when each spoken reply finishes."""
    finished=Signal()
    def __init__(self):
        super().__init__()
        self._queue=queue.Queue()
        self._thread=threading.Thread(target=self._run,daemon=True,name="PotatoSpeech")
        self._thread.start()
    def _clear_pending(self):
        try:
            while True:
                self._queue.get_nowait()
        except queue.Empty:
            pass
    def speak(self,text):
        value=str(text or "").strip()
        if not value: return
        self._clear_pending()
        self._queue.put(value[:5000])
    def stop(self):
        self._clear_pending()
        try:
            import pyttsx3
            engine=pyttsx3.init()
            engine.stop()
        except Exception:
            pass
    def _run(self):
        try:
            import pyttsx3
            engine=pyttsx3.init()
            engine.setProperty("rate",175)
        except Exception:
            engine=None
        while True:
            text=self._queue.get()
            if text is None:
                break
            try:
                if engine is not None:
                    engine.say(text)
                    engine.runAndWait()
            except Exception:
                pass
            finally:
                self.finished.emit()
