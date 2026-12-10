from datetime import datetime,timezone

class ConversationRepository:
    def __init__(self,database,username):
        self.db=database; self.username=username; self.active_id=None
    def start(self,title="New conversation"):
        self.active_id=self.db.create_conversation(self.username,title,datetime.now(timezone.utc).isoformat())
        return self.active_id
    def ensure(self,title="New conversation"):
        return self.active_id or self.start(title)
    def add(self,role,content):
        if role not in {"user","model"}: raise ValueError("Unsupported role")
        self.db.save_message(self.ensure(content[:80]),role,content[:20_000],datetime.now(timezone.utc).isoformat())
    def history(self,limit=16):
        return self.db.recent_messages(self.active_id,limit) if self.active_id else []
