import pytest
from models.commands import ActionType,PCAction
from safety.policy import PolicyError,SafetyPolicy

def test_allowlisted_app():
    action=PCAction(ActionType.OPEN_APP,target="notepad")
    assert SafetyPolicy().validate(action)==action

def test_unknown_app_blocked():
    with pytest.raises(PolicyError):
        SafetyPolicy().validate(PCAction(ActionType.OPEN_APP,target="unknown"))

def test_arbitrary_action_enum_is_rejected():
    with pytest.raises(ValueError): ActionType("run_shell")
