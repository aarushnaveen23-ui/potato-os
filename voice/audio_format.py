import io
import wave

def validate_wav(data,maximum_bytes=2_000_000):
    raw=bytes(data or b"")
    if not raw or len(raw)>maximum_bytes: raise ValueError("Audio is empty or too large.")
    try:
        with wave.open(io.BytesIO(raw),"rb") as wav:
            if wav.getnchannels()!=1 or wav.getsampwidth()!=2:
                raise ValueError("Audio must be mono 16-bit WAV.")
            if wav.getframerate()<8000 or wav.getframerate()>48000:
                raise ValueError("Audio sample rate is not supported.")
    except wave.Error as exc: raise ValueError("The microphone did not provide a valid WAV file.") from exc
    return raw
