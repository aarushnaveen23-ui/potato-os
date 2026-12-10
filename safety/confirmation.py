from models.commands import ActionType
from safety.policy import SafetyPolicy

class ConfirmationRules:
    def __init__(self, policy=None):
        self.policy = policy or SafetyPolicy()

    def prompt_for(self, action):
        self.policy.validate(action)
        if action.action_type == ActionType.OPEN_FILES:
            return None
        return f"Confirm this PC action: {action.description or action.action_type.value}"
