from core.config import DEFAULT_MODEL


class SettingsStore:
    """Non-secret Gemini model preferences; API credentials live in the OS vault."""

    def __init__(self, database):
        self.db = database

    @property
    def model(self):
        return self.db.get_preference("gemini_model", DEFAULT_MODEL)

    def set_model(self, value):
        model = str(value).strip()
        if not model or len(model) > 120 or any(ch.isspace() for ch in model):
            raise ValueError("Enter a valid Gemini model ID.")
        self.db.set_preference("gemini_model", model)
