from data.database import Database
from data.repositories import ConversationRepository


def test_conversation_history_can_be_listed_and_reopened(tmp_path):
    database = Database(tmp_path / "potato.sqlite3")
    repository = ConversationRepository(database, "Aarush")
    repository.add("user", "Help me with Python")
    first_id = repository.active_id
    repository.add("model", "Sure, let's work through it.")

    items = repository.list_for_user()
    assert len(items) == 1
    assert items[0]["id"] == first_id
    assert items[0]["title"] == "Help me with Python"

    repository.active_id = None
    messages = repository.switch(first_id)
    assert [message["role"] for message in messages] == ["user", "model"]
    assert messages[-1]["content"] == "Sure, let's work through it."


def test_conversation_history_is_scoped_to_local_account(tmp_path):
    database = Database(tmp_path / "potato.sqlite3")
    owner = ConversationRepository(database, "Owner")
    owner.add("user", "Private conversation")
    conversation_id = owner.active_id

    other_user = ConversationRepository(database, "Other")
    assert other_user.list_for_user() == []
    try:
        other_user.switch(conversation_id)
    except ValueError as exc:
        assert "does not belong" in str(exc)
    else:
        raise AssertionError("A different local account opened another account's chat")
