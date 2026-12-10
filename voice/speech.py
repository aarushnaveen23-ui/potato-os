import queue
import threading

class SpeechEngine:
    """Non-blocking local speech output. No separate cloud voice provider."""
    def __init__(self):
        self._queue=queue.Queue()
        self._thread=threading.Thread(target=self._run,daemon=True,name="PotatoSpeech")
        self._thread.start()
    def speak(self,text):
        value=str(text or "").strip()
        if not value: return
        try:
            while True: self._queue.get_nowait()
        except queue.Empty: pass
        self._queue.put(value[:5000])
    def stop(self):
        try:
            import pyttsx3
            engine=pyttsx3.init(); engine.stop()
        except Exception: pass
    def _run(self):
        try:
            import pyttsx3
            engine=pyttsx3.init(); engine.setProperty("rate",175)
            while True:
                text=self._queue.get()
                if text is None: break
                try: engine.say(text); engine.runAndWait()
                except Exception: continue
        except Exception:
            return
