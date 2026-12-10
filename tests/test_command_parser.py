from models.command_parser import parse_command
from models.commands import ActionType

def test_open_notepad():
    action=parse_command("Open Notepad")
    assert action.action_type is ActionType.OPEN_APP and action.target=="notepad"

def test_wifi_settings():
    action=parse_command("show Wi-Fi settings")
    assert action.action_type is ActionType.OPEN_SETTINGS and action.target=="network"

def test_lock_request():
    assert parse_command("lock my PC").action_type is ActionType.LOCK_PC

def test_unknown_shell_text_is_not_parsed():
    assert parse_command("run powershell Remove-Item C:\\Users") is None
