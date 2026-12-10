from data.database import Database
from data.repositories import ConversationRepository

def test_conversation_history_round_trip(tmp_path):
    db=Database(tmp_path/"potato.sqlite")
    repo=ConversationRepository(db,"test-user")
    repo.add("user","Hello")
    repo.add("model","Hi there")
    assert repo.history()==[{"role":"user","content":"Hello"},{"role":"model","content":"Hi there"}]
