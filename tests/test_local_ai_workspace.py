from pathlib import Path

from data.database import Database
from data.repositories import ConversationRepository
from services.local_workspace import LibraryService, ProjectService


def test_pinned_chats_appear_before_recent_chats(tmp_path):
    db = Database(tmp_path / "potato.sqlite3")
    repo = ConversationRepository(db, "Owner")
    repo.add("user", "First chat")
    first = repo.active_id
    repo.active_id = None
    repo.add("user", "Second chat")
    second = repo.active_id
    repo.pin(first, True)
    rows = repo.list_for_user()
    assert rows[0]["id"] == first
    assert rows[0]["is_pinned"] == 1
    assert rows[1]["id"] == second


def test_library_indexes_only_supported_text_in_chosen_folder(tmp_path):
    root = tmp_path / "approved"
    root.mkdir()
    (root / "notes.md").write_text("Potato local library architecture", encoding="utf-8")
    (root / "installer.exe").write_bytes(b"not indexed")
    outside = tmp_path / "outside.txt"
    outside.write_text("outside file", encoding="utf-8")
    service = LibraryService(Database(tmp_path / "db.sqlite3"), "Owner")
    result = service.index_folder(root)
    assert result["indexed"] == 1
    hits = service.search("potato architecture")
    assert len(hits) == 1 and hits[0]["display_name"] == "notes.md"
    row = hits[0]
    service.db.execute("UPDATE library_items SET path=? WHERE id=?", (str(outside), row["id"]))
    try:
        service.resolve_item(row["id"])
    except PermissionError:
        pass
    else:
        raise AssertionError("Library allowed a file outside its selected folder")


def test_project_starters_are_created_inside_project_root(tmp_path):
    root = tmp_path / "Projects"
    service = ProjectService(Database(tmp_path / "db.sqlite3"), "Owner", root)
    project = service.create("My First Project", "python")
    path = Path(project["path"]).resolve()
    assert path.parent == root.resolve()
    assert (path / "main.py").is_file()
    assert service.get(project["id"])["name"] == "My-First-Project"
