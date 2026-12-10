import pytest
from hands.file_manager import FileManager,FileScopeError

def test_create_and_read_text_file(tmp_path):
    root=tmp_path/"workspace"; root.mkdir()
    manager=FileManager(); manager.choose_root(root)
    file=manager.create_text_file("notes","Hello POTATO")
    assert manager.read_text(file)=="Hello POTATO"
    assert file.parent==root

def test_reject_path_traversal(tmp_path):
    root=tmp_path/"workspace"; root.mkdir()
    manager=FileManager(); manager.choose_root(root)
    with pytest.raises(FileScopeError): manager.resolve(root.parent/"private.txt")
