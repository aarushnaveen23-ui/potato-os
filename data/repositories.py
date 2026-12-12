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
    def list_for_user(self,limit=50):
        return self.db.list_conversations(self.username,limit)
    def switch(self,conversation_id):
        cid=int(conversation_id)
        row=self.db.fetch_one("SELECT id FROM conversations WHERE id=? AND username=?",(cid,self.username))
        if not row: raise ValueError("That chat does not belong to this local account.")
        self.active_id=cid
        self.db.execute("UPDATE conversations SET last_opened_at=? WHERE id=? AND username=?",
                        (datetime.now(timezone.utc).isoformat(),cid,self.username))
        return self.db.get_conversation_messages(cid,self.username)
    def pin(self,conversation_id,pinned=True):
        self.db.set_conversation_pinned(conversation_id,self.username,pinned)
    def add_to(self,conversation_id,role,content):
        if role not in {"user","model"}: raise ValueError("Unsupported role")
        cid=int(conversation_id)
        row=self.db.fetch_one("SELECT id FROM conversations WHERE id=? AND username=?",(cid,self.username))
        if not row: raise ValueError("That chat does not belong to this local account.")
        self.db.save_message(cid,role,str(content)[:20_000],datetime.now(timezone.utc).isoformat())
