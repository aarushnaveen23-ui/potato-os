import io,wave
import pytest
from voice.audio_format import validate_wav

def make_wav():
    buffer=io.BytesIO()
    with wave.open(buffer,"wb") as wav:
        wav.setnchannels(1); wav.setsampwidth(2); wav.setframerate(16000); wav.writeframes(b"\x00\x00"*160)
    return buffer.getvalue()

def test_wav_validation_accepts_mono_pcm():
    assert validate_wav(make_wav())

def test_wav_validation_rejects_empty_audio():
    with pytest.raises(ValueError): validate_wav(b"")
