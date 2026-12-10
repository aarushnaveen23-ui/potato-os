import re
from models.commands import ActionType,PCAction

APP_NAMES={"notepad":"notepad","calculator":"calculator","calc":"calculator",
 "file explorer":"file explorer","explorer":"file explorer","paint":"paint",
 "task manager":"task manager","chrome":"chrome","google chrome":"chrome",
 "edge":"edge","microsoft edge":"edge"}
SETTING_NAMES={"sound":"sound","audio":"sound","display":"display","screen":"display",
 "wifi":"network","wi-fi":"network","network":"network","bluetooth":"bluetooth",
 "notifications":"notifications","personalization":"personalization",
 "windows update":"windows update","updates":"windows update","system":"system"}

def parse_command(text):
    value=re.sub(r"[.!?]+$","",str(text or "").strip().lower())
    if value in {"open file manager","show my files","open files"}:
        return PCAction(ActionType.OPEN_FILES,description="Open POTATO File Manager")
    if value in {"lock pc","lock my pc","lock computer","lock my computer"}:
        return PCAction(ActionType.LOCK_PC,description="Lock this Windows session")
    app=re.fullmatch(r"(?:open|launch|start)\s+(.+)",value)
    if app and app.group(1).strip() in APP_NAMES:
        target=APP_NAMES[app.group(1).strip()]
        return PCAction(ActionType.OPEN_APP,target,f"Open {target}")
    setting=re.fullmatch(r"(?:open|show)\s+(.+?)\s+settings",value)
    if setting and setting.group(1).strip() in SETTING_NAMES:
        target=SETTING_NAMES[setting.group(1).strip()]
        return PCAction(ActionType.OPEN_SETTINGS,target,f"Open {target} settings")
    return None
