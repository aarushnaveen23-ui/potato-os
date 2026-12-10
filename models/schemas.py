from dataclasses import dataclass
from datetime import datetime

@dataclass(frozen=True)
class FileEntry:
    name:str
    path:str
    is_directory:bool
    size_bytes:int
    modified_at:datetime|None=None

@dataclass(frozen=True)
class ChatMessage:
    role:str
    content:str
    created_at:datetime
