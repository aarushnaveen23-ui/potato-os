from models.command_parser import parse_command

def recognize_local_command(transcript):
    """Only deterministic allowlisted phrases become a PC action."""
    return parse_command(transcript)
