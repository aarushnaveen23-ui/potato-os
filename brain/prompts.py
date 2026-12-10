from persona.potato import SYSTEM_PERSONA

def build_system_instruction(device_summary=""):
    extra=f"\nLocal device summary (non-sensitive): {device_summary}" if device_summary else ""
    return SYSTEM_PERSONA+extra

TRANSCRIBE_PROMPT="Transcribe the spoken words accurately. Keep the original language. Return only the transcription."
