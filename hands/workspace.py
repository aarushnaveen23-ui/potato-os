from pathlib import Path
from hands.file_manager import FileManager

class Workspace:
    def __init__(self,root=None):
        self.files=FileManager()
        if root: self.select(root)
    def select(self,path): return self.files.choose_root(path)
    @property
    def root(self): return self.files.root
    def child_count(self):
        if not self.root: return 0
        return sum(1 for item in self.root.iterdir() if not item.is_symlink())
