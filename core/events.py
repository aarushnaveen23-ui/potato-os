from dataclasses import dataclass
from datetime import datetime,timezone

@dataclass(frozen=True)
class AppEvent:
    name:str
    message:str
    created_at:str
    @classmethod
    def make(cls,name,message):
        return cls(name,message,datetime.now(timezone.utc).isoformat())
