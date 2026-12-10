from pathlib import Path
from dataclasses import dataclass
from platformdirs import user_data_path, user_log_path

@dataclass(frozen=True)
class AppPaths:
    data: Path
    logs: Path
    workspace: Path

    @classmethod
    def discover(cls):
        data=Path(user_data_path("POTATO OS","PotatoKingdom"))
        logs=Path(user_log_path("POTATO OS","PotatoKingdom"))
        workspace=Path.home()/"Documents"/"POTATO-OS-Workspace"
        for item in (data,logs,workspace): item.mkdir(parents=True,exist_ok=True)
        return cls(data,logs,workspace)

    @property
    def database(self): return self.data/"potato.sqlite3"
