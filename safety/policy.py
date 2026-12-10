from models.commands import ActionType

ALLOWED_APPS={"notepad":"notepad.exe","calculator":"calc.exe","file explorer":"explorer.exe",
 "paint":"mspaint.exe","task manager":"taskmgr.exe","chrome":"chrome.exe","edge":"msedge.exe"}
ALLOWED_SETTINGS={"sound":"ms-settings:sound","display":"ms-settings:display",
 "network":"ms-settings:network-status","bluetooth":"ms-settings:bluetooth",
 "notifications":"ms-settings:notifications","personalization":"ms-settings:personalization",
 "windows update":"ms-settings:windowsupdate","system":"ms-settings:about"}
ALLOWED_ACTIONS={ActionType.OPEN_APP,ActionType.OPEN_SETTINGS,ActionType.LOCK_PC,ActionType.OPEN_FILES}

class PolicyError(PermissionError): pass
class SafetyPolicy:
    def validate(self,action):
        if action.action_type not in ALLOWED_ACTIONS: raise PolicyError("This PC action is not supported.")
        if action.action_type==ActionType.OPEN_APP and action.target not in ALLOWED_APPS:
            raise PolicyError("That app is not on the approved launcher list.")
        if action.action_type==ActionType.OPEN_SETTINGS and action.target not in ALLOWED_SETTINGS:
            raise PolicyError("That Windows Settings page is not approved.")
        if action.action_type in {ActionType.LOCK_PC,ActionType.OPEN_FILES} and action.target:
            raise PolicyError("This action does not accept custom parameters.")
        return action
    def needs_confirmation(self,action):
        return action.action_type != ActionType.OPEN_FILES
