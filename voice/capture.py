import io
import queue
import threading
import wave
from PySide6.QtCore import QThread,Signal

class VoiceListener(QThread):
    audio_ready=Signal(bytes)
    status=Signal(str)
    failed=Signal(str)

    def __init__(self,sample_rate=16000,silence_seconds=0.85,energy_threshold=0.014,maximum_seconds=12):
        super().__init__()
        self.sample_rate=sample_rate
        self.silence_seconds=silence_seconds
        self.energy_threshold=energy_threshold
        self.maximum_seconds=maximum_seconds
        self._stop_event=threading.Event()

    def stop(self):
        self._stop_event.set()
        self.wait(3000)

    def _wav(self,frames):
        import numpy as np
        data=np.concatenate(frames).astype(np.int16,copy=False)
        buf=io.BytesIO()
        with wave.open(buf,"wb") as out:
            out.setnchannels(1); out.setsampwidth(2); out.setframerate(self.sample_rate)
            out.writeframes(data.tobytes())
        return buf.getvalue()

    def run(self):
        try:
            import numpy as np
            import sounddevice as sd
            chunks=queue.Queue(maxsize=250)
            block=int(self.sample_rate*0.02)
            def callback(indata,frames,timing,status):
                if status: self.status.emit(str(status))
                try: chunks.put_nowait(indata.copy())
                except queue.Full: pass
            speech=[]; pre=[]; active=False; quiet=0; starts=0
            quiet_limit=max(1,int(self.silence_seconds/0.02))
            max_frames=max(1,int(self.maximum_seconds/0.02))
            self.status.emit("Microphone listening. Speak naturally, then pause.")
            with sd.InputStream(samplerate=self.sample_rate,channels=1,dtype="int16",blocksize=block,callback=callback):
                while not self._stop_event.is_set():
                    try: frame=chunks.get(timeout=0.2)
                    except queue.Empty: continue
                    samples=frame.astype(np.float32)
                    rms=float(np.sqrt(np.mean(samples*samples))/32768.0)
                    if not active:
                        pre.append(frame); pre=pre[-10:]
                        starts=starts+1 if rms>=self.energy_threshold else 0
                        if starts>=3:
                            active=True; speech=list(pre); quiet=0
                            self.status.emit("Voice detected. Listening...")
                    else:
                        speech.append(frame)
                        quiet=quiet+1 if rms<self.energy_threshold*0.75 else 0
                        if quiet>=quiet_limit or len(speech)>=max_frames:
                            if len(speech)>=12: self.audio_ready.emit(self._wav(speech))
                            active=False; speech=[]; pre=[]; quiet=0; starts=0
            self.status.emit("Voice listening stopped.")
        except Exception as exc:
            self.failed.emit(f"Microphone error: {exc}. Check Windows microphone permission and the selected input device.")
