from dataclasses import dataclass
from enum import Enum

class ActionType(str,Enum):
    OPEN_APP="open_app"
    OPEN_SETTINGS="open_settings"
    LOCK_PC="lock_pc"
    OPEN_FILES="open_files"

@dataclass(frozen=True)
class PCAction:
    action_type:ActionType
    target:str=""
    description:str=""
