from dataclasses import dataclass
from core.config import AppConfig
from core.paths import AppPaths
from data.database import Database

@dataclass
class RuntimeContext:
    paths: AppPaths
    config: AppConfig
    database: Database

    @classmethod
    def create(cls):
        paths=AppPaths.discover()
        return cls(paths,AppConfig.from_environment(),Database(paths.database))
