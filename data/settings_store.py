from core.config import DEFAULT_MODEL

class SettingsStore:
    """Non-secret local model and Gemini speech-transcription preferences."""
    def __init__(self,database): self.db=database
    @property
    def model(self): return self.db.get_preference("gemini_model",DEFAULT_MODEL)
    def set_model(self,value):
        model=str(value).strip()
        if not model or len(model)>120 or any(ch.isspace() for ch in model):
            raise ValueError("Enter a valid Gemini model ID.")
        self.db.set_preference("gemini_model",model)
    @property
    def local_model(self): return self.db.get_preference("local_model","qwen2.5-coder:7b")
    def set_local_model(self,value):
        model=str(value).strip()
        if not model or len(model)>120 or any(ch.isspace() for ch in model):
            raise ValueError("Enter the exact model name shown by 'ollama list'.")
        self.db.set_preference("local_model",model)
