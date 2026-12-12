import sqlite3
from pathlib import Path
from contextlib import contextmanager

class Database:
    """SQLite persistence with separate connections for thread safety."""
    def __init__(self,path:Path):
        self.path=Path(path); self.path.parent.mkdir(parents=True,exist_ok=True); self.initialize()
    @contextmanager
    def connect(self):
        db=sqlite3.connect(self.path,timeout=15); db.row_factory=sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON"); db.execute("PRAGMA journal_mode=WAL")
        try:
            yield db; db.commit()
        except Exception:
            db.rollback(); raise
        finally: db.close()
    def initialize(self):
        with self.connect() as db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS users(
              id INTEGER PRIMARY KEY, username TEXT NOT NULL UNIQUE COLLATE NOCASE,
              salt BLOB NOT NULL, password_hash BLOB NOT NULL,
              failed_attempts INTEGER NOT NULL DEFAULT 0, locked_until REAL NOT NULL DEFAULT 0,
              created_at TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS preferences(key TEXT PRIMARY KEY,value TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS conversations(
              id INTEGER PRIMARY KEY, username TEXT NOT NULL, title TEXT NOT NULL, created_at TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS messages(
              id INTEGER PRIMARY KEY, conversation_id INTEGER NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
              role TEXT NOT NULL CHECK(role IN ('user','model')), content TEXT NOT NULL, created_at TEXT NOT NULL);
            CREATE INDEX IF NOT EXISTS idx_messages_conversation ON messages(conversation_id,id);
            CREATE TABLE IF NOT EXISTS audit_events(
              id INTEGER PRIMARY KEY, username TEXT, action TEXT NOT NULL, detail TEXT NOT NULL, created_at TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS reminders(
              id INTEGER PRIMARY KEY, username TEXT NOT NULL, text TEXT NOT NULL,
              due_at TEXT NOT NULL, created_at TEXT NOT NULL,
              status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending','fired','cancelled')));
            CREATE INDEX IF NOT EXISTS idx_reminders_due ON reminders(username,status,due_at);
            """)
    def fetch_one(self,query,params=()):
        with self.connect() as db: return db.execute(query,params).fetchone()
    def fetch_all(self,query,params=()):
        with self.connect() as db: return list(db.execute(query,params).fetchall())
    def execute(self,query,params=()):
        with self.connect() as db: return int(db.execute(query,params).lastrowid or 0)
    def user_count(self):
        row=self.fetch_one("SELECT COUNT(*) AS n FROM users")
        return int(row["n"] if row else 0)
    def get_preference(self,key,default=""):
        row=self.fetch_one("SELECT value FROM preferences WHERE key=?",(key,))
        return str(row["value"]) if row else default
    def set_preference(self,key,value):
        with self.connect() as db:
            db.execute("INSERT INTO preferences(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",(key,value))
    def create_conversation(self,username,title,created_at):
        return self.execute("INSERT INTO conversations(username,title,created_at) VALUES(?,?,?)",(username,title[:90],created_at))
    def save_message(self,cid,role,content,created_at):
        self.execute("INSERT INTO messages(conversation_id,role,content,created_at) VALUES(?,?,?,?)",(cid,role,content,created_at))
    def recent_messages(self,cid,limit=16):
        rows=self.fetch_all("SELECT role,content FROM messages WHERE conversation_id=? ORDER BY id DESC LIMIT ?",(cid,max(1,min(40,limit))))
        return [{"role":r["role"],"content":r["content"]} for r in reversed(rows)]
    def list_conversations(self,username,limit=50):
        rows=self.fetch_all(
            "SELECT id,title,created_at FROM conversations WHERE username=? ORDER BY id DESC LIMIT ?",
            (username,max(1,min(100,int(limit))))
        )
        return [dict(row) for row in rows]
    def get_conversation_messages(self,cid,username):
        rows=self.fetch_all(
            "SELECT m.role,m.content,m.created_at FROM messages AS m "
            "JOIN conversations AS c ON c.id=m.conversation_id "
            "WHERE c.id=? AND c.username=? ORDER BY m.id ASC",
            (int(cid),username)
        )
        return [dict(row) for row in rows]
    def write_audit(self,user,action,detail,created_at):
        self.execute("INSERT INTO audit_events(username,action,detail,created_at) VALUES(?,?,?,?)",(user,action[:80],detail[:500],created_at))
