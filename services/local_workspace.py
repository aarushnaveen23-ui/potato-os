import os
import re
from datetime import datetime, timezone
from pathlib import Path


TEXT_EXTENSIONS = {
    ".txt", ".md", ".py", ".pyi", ".js", ".jsx", ".ts", ".tsx", ".html", ".css",
    ".json", ".toml", ".yaml", ".yml", ".ini", ".cfg", ".csv", ".log", ".sql",
    ".xml", ".sh", ".bat", ".ps1", ".java", ".c", ".cpp", ".h", ".hpp", ".rs", ".go"
}
SKIP_DIRS = {".git", ".hg", ".svn", ".venv", "venv", "node_modules", "__pycache__",
             "dist", "build", "target", "$recycle.bin", "system volume information"}
MAX_INDEXED_FILES = 2000
MAX_FILE_BYTES = 256_000
MAX_EXCERPT_CHARS = 20_000


class LibraryService:
    """A private, local-only text index for folders explicitly selected by the user."""
    def __init__(self, database, username):
        self.db = database
        self.username = username

    def index_folder(self, folder):
        root = Path(folder).expanduser().resolve(strict=True)
        if not root.is_dir():
            raise NotADirectoryError("Choose a folder.")
        now = datetime.now(timezone.utc).isoformat()
        self.db.add_library_root(self.username, str(root), now)
        count = 0
        for current, dirs, files in os.walk(root, topdown=True, followlinks=False):
            current_path = Path(current)
            dirs[:] = [name for name in dirs if name.casefold() not in SKIP_DIRS
                       and not name.startswith(".") and not (current_path / name).is_symlink()]
            for name in files:
                if count >= MAX_INDEXED_FILES:
                    break
                path = current_path / name
                if path.is_symlink() or path.suffix.lower() not in TEXT_EXTENSIONS:
                    continue
                try:
                    resolved = path.resolve(strict=True)
                    resolved.relative_to(root)
                    stat = resolved.stat()
                    if not resolved.is_file() or stat.st_size > MAX_FILE_BYTES:
                        continue
                    excerpt = resolved.read_text(encoding="utf-8", errors="replace")[:MAX_EXCERPT_CHARS]
                    self.db.upsert_library_item(
                        self.username, str(root), str(resolved), resolved.name, resolved.suffix.lower(),
                        stat.st_size, excerpt,
                        datetime.fromtimestamp(stat.st_mtime, timezone.utc).isoformat(), now
                    )
                    count += 1
                except (OSError, ValueError):
                    continue
            if count >= MAX_INDEXED_FILES:
                break
        return {"root": str(root), "indexed": count, "limit_reached": count >= MAX_INDEXED_FILES}

    def list_items(self, limit=200):
        return self.db.list_library_items(self.username, limit)

    def search(self, query, limit=30):
        terms = []
        for term in re.findall(r"[\w.-]{2,}", str(query or "").casefold()):
            if term not in terms:
                terms.append(term)
        return self.db.search_library_items(self.username, terms[:8], limit)

    def resolve_item(self, item_id):
        item = self.db.get_library_item(item_id, self.username)
        if not item:
            raise FileNotFoundError("That Library item is not available for this local account.")
        root = Path(item["root_path"]).resolve(strict=True)
        path = Path(item["path"]).resolve(strict=True)
        if not root.is_dir() or not path.is_file():
            raise FileNotFoundError("The indexed file no longer exists.")
        try:
            path.relative_to(root)
        except ValueError as exc:
            raise PermissionError("This file is outside its approved Library folder.") from exc
        return path, item

    def context_for_query(self, query, max_chars=9000):
        newline = chr(10)
        parts = []
        total = 0
        for item in self.search(query, limit=4):
            try:
                path, _ = self.resolve_item(item["id"])
                excerpt = path.read_text(encoding="utf-8", errors="replace")[:4000]
            except (OSError, ValueError, PermissionError):
                continue
            block = f"{newline}[Private local source: {path}]{newline}{excerpt}{newline}"
            if total + len(block) > max_chars:
                break
            parts.append(block)
            total += len(block)
        return newline.join(parts)


class ProjectService:
    """Creates project starter folders beneath Documents/POTATO-OS-Projects."""
    def __init__(self, database, username, root=None):
        self.db = database
        self.username = username
        self.root = Path(root or (Path.home() / "Documents" / "POTATO-OS-Projects")).expanduser()
        self.root.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def safe_name(value):
        name = re.sub(r"[^A-Za-z0-9 _-]", "", str(value or "")).strip()
        name = re.sub(r"\s+", "-", name)[:60].strip("-_")
        if not name:
            raise ValueError("Enter a project name using letters or numbers.")
        return name

    def create(self, name, project_type="python"):
        safe = self.safe_name(name)
        kind = str(project_type).casefold().strip()
        if kind not in {"python", "web", "empty"}:
            raise ValueError("Choose Python, Web, or Empty project.")
        target = (self.root / safe).resolve()
        target.relative_to(self.root.resolve())
        target.mkdir(parents=False, exist_ok=False)
        nl = chr(10)
        templates = {
            "python": {
                "README.md": f"# {safe}{nl}{nl}Your POTATO OS Python project.{nl}",
                "main.py": nl.join([
                    "def main():",
                    f'    print("Hello from {safe}!")',
                    "",
                    'if __name__ == "__main__":',
                    "    main()",
                    "",
                ]),
                ".gitignore": nl.join(["__pycache__/", ".venv/", "*.pyc", ""]),
            },
            "web": {
                "README.md": f"# {safe}{nl}{nl}Your POTATO OS web project.{nl}",
                "index.html": nl.join([
                    "<!doctype html>",
                    '<html lang="en">',
                    "<head>",
                    '  <meta charset="utf-8">',
                    '  <meta name="viewport" content="width=device-width,initial-scale=1">',
                    f"  <title>{safe}</title>",
                    '  <link rel="stylesheet" href="style.css">',
                    "</head>",
                    "<body>",
                    f"  <main><h1>{safe}</h1><p>Your project starts here.</p></main>",
                    '  <script src="app.js"></script>',
                    "</body>",
                    "</html>",
                    "",
                ]),
                "style.css": "body{font-family:Segoe UI,Arial,sans-serif;margin:3rem;background:#fff7eb;color:#493723}" + nl,
                "app.js": f'console.log("{safe} is ready");{nl}',
            },
            "empty": {"README.md": f"# {safe}{nl}{nl}Project workspace created by POTATO OS.{nl}"},
        }
        for filename, content in templates[kind].items():
            with (target / filename).open("x", encoding="utf-8", newline="") as handle:
                handle.write(content)
        project_id = self.db.create_project(
            self.username, safe, kind, str(target), datetime.now(timezone.utc).isoformat()
        )
        return self.db.get_project(project_id, self.username)

    def list_projects(self):
        return self.db.list_projects(self.username)

    def get(self, project_id):
        project = self.db.get_project(project_id, self.username)
        if not project:
            raise FileNotFoundError("That project does not belong to this local account.")
        path = Path(project["path"]).resolve(strict=True)
        try:
            path.relative_to(self.root.resolve())
        except ValueError as exc:
            raise PermissionError("Project path is outside the POTATO projects folder.") from exc
        if not path.is_dir():
            raise FileNotFoundError("Project folder no longer exists.")
        return project
