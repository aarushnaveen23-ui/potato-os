from safety.sanitizer import clean_user_text,safe_display_name

def test_null_byte_removed():
    assert clean_user_text("hello\\x00world")=="helloworld"

def test_names_cannot_contain_path_separators():
    assert "/" not in safe_display_name("../bad/name")
    assert "\\\\" not in safe_display_name("..\\bad")
