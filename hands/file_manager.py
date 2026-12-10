from pathlib import Path
from datetime import datetime
from models.schemas import FileEntry
from safety.sanitizer import safe_display_name

class FileScopeError(PermissionError): pass

class FileManager:
    """Read/create/open helper restricted to one folder selected by the user."""
    TEXT_EXTENSIONS={".txt",".md",".py",".json",".csv",".log",".yaml",".yml"}
    def __init__(self,maximum_file_bytes=120_000):
        self.root=None
        self.maximum_file_bytes=maximum_file_bytes
    def choose_root(self,folder):
        root=Path(folder).expanduser().resolve(strict=True)
        if not root.is_dir(): raise NotADirectoryError("Choose a folder, not a file.")
        self.root=root
        return root
    def resolve(self,item):
        if self.root is None: raise FileScopeError("Choose a workspace folder first.")
        candidate=Path(item).expanduser()
        if not candidate.is_absolute(): candidate=self.root/candidate
        resolved=candidate.resolve(strict=False)
        try: relative=resolved.relative_to(self.root)
        except ValueError as exc: raise FileScopeError("That path is outside the selected workspace.") from exc
        current=self.root
        for part in relative.parts:
            current=current/part
            if current.is_symlink(): raise FileScopeError("Symbolic links are not supported.")
        return resolved
    def list_entries(self,folder=None):
        target=self.resolve(folder if folder is not None else self.root)
        if not target.is_dir(): raise NotADirectoryError(str(target))
        entries=[]
        for child in sorted(target.iterdir(),key=lambda p:(not p.is_dir(),p.name.casefold()))[:500]:
            if child.is_symlink(): continue
            stat=child.stat()
            entries.append(FileEntry(child.name,str(child),child.is_dir(),0 if child.is_dir() else stat.st_size,
                                     datetime.fromtimestamp(stat.st_mtime)))
        return entries
    def create_folder(self,name,parent=None):
        if self.root is None: raise FileScopeError("Choose a workspace folder first.")
        safe=safe_display_name(name,60)
        target=self.resolve((Path(parent) if parent else self.root)/safe)
        target.mkdir(parents=False,exist_ok=False)
        return target
    def create_text_file(self,name,content="",parent=None):
        if self.root is None: raise FileScopeError("Choose a workspace folder first.")
        safe=safe_display_name(name,60)
        if not safe.lower().endswith(".txt"): safe+=".txt"
        target=self.resolve((Path(parent) if parent else self.root)/safe)
        # Exclusive creation prevents accidentally overwriting an existing file.
        with target.open("x",encoding="utf-8",newline="\n") as handle:
            handle.write(str(content)[:20_000])
        return target
    def read_text(self,item):
        target=self.resolve(item)
        if not target.is_file() or target.suffix.lower() not in self.TEXT_EXTENSIONS:
            raise ValueError("This file type is not supported for text preview.")
        if target.stat().st_size>self.maximum_file_bytes: raise ValueError("File is too large for preview.")
        return target.read_text(encoding="utf-8",errors="replace")
