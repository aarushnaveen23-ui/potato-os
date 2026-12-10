from voice.commands import recognize_local_command
from models.commands import ActionType

def test_voice_phrase_maps_to_safe_action():
    action=recognize_local_command("open calculator")
    assert action.action_type is ActionType.OPEN_APP
    assert action.target=="calculator"

def test_unknown_voice_phrase_is_not_a_pc_command():
    assert recognize_local_command("run a random powershell command") is None
