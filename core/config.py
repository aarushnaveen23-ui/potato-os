from dataclasses import dataclass
import os

# Current stable default. Users may enter another supported Gemini model in Settings.
DEFAULT_MODEL="gemini-3.5-flash-lite"
GEMINI_BASE_URL="https://generativelanguage.googleapis.com/v1beta"

@dataclass(frozen=True)
class AppConfig:
    model:str=DEFAULT_MODEL
    timeout:int=60
    max_history:int=16
    max_file_bytes:int=120_000
    sample_rate:int=16_000
    silence_seconds:float=0.85
    voice_threshold:float=0.014

    @classmethod
    def from_environment(cls):
        try: timeout=max(15,min(180,int(os.getenv("POTATO_REQUEST_TIMEOUT","60"))))
        except ValueError: timeout=60
        return cls(model=os.getenv("POTATO_GEMINI_MODEL",DEFAULT_MODEL).strip() or DEFAULT_MODEL,timeout=timeout)
