from pathlib import Path
import shutil

def backup_database(database_path,destination):
    """Copy the local database to a user-chosen backup folder."""
    source=Path(database_path).resolve(strict=True)
    target_dir=Path(destination).expanduser().resolve(strict=True)
    if not target_dir.is_dir(): raise NotADirectoryError(str(target_dir))
    target=target_dir/(source.name+".backup")
    shutil.copy2(source,target)
    return target
