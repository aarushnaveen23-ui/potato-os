SUPPORTED_REPLY_LANGUAGES=("English","Hindi","Hinglish","Spanish","French","Japanese","Chinese","Russian")

def language_instruction(language):
    value=str(language or "English").strip()
    if value not in SUPPORTED_REPLY_LANGUAGES: value="English"
    return f"Reply in {value}, unless the user asks you to switch languages."
