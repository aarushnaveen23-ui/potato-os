import pytest
from data.database import Database
from services.auth_service import AuthService,AuthenticationError,AccountLocked

def test_register_login_and_salted_hash(tmp_path):
    db=Database(tmp_path/"users.sqlite")
    auth=AuthService(db)
    assert auth.register("potato-user","correct-horse-battery")=="potato-user"
    assert auth.authenticate("potato-user","correct-horse-battery")=="potato-user"
    row=db.fetch_one("SELECT salt,password_hash FROM users")
    assert len(bytes(row["salt"]))==16
    assert bytes(row["password_hash"])!=b"correct-horse-battery"

def test_lock_after_repeated_failed_logins(tmp_path):
    auth=AuthService(Database(tmp_path/"users.sqlite"))
    auth.register("potato-user","correct-horse-battery")
    for _ in range(auth.MAX_ATTEMPTS):
        with pytest.raises(AuthenticationError): auth.authenticate("potato-user","wrong-password")
    with pytest.raises(AccountLocked): auth.authenticate("potato-user","correct-horse-battery")
