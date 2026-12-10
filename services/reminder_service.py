from datetime import datetime,timezone

class ReminderService:
    """SQLite-backed reminders. The UI polls this service while the app is open."""
    def __init__(self,database,username):
        self.db=database
        self.username=username

    def add(self,text,due_at):
        value=str(text or "").strip()
        if not value or len(value)>240: raise ValueError("Reminder text must be 1–240 characters.")
        if not isinstance(due_at,str) or not due_at: raise ValueError("Choose a reminder date and time.")
        return self.db.execute(
            "INSERT INTO reminders(username,text,due_at,created_at,status) VALUES(?,?,?,?,?)",
            (self.username,value,due_at,datetime.now(timezone.utc).isoformat(),"pending")
        )

    def pending(self):
        return self.db.fetch_all(
            "SELECT id,text,due_at FROM reminders WHERE username=? AND status='pending' ORDER BY due_at",
            (self.username,)
        )

    def due(self,now_iso=None):
        moment=now_iso or datetime.now(timezone.utc).isoformat()
        with self.db.connect() as connection:
            rows=connection.execute(
                "SELECT id,text,due_at FROM reminders WHERE username=? AND status='pending' AND due_at<=?",
                (self.username,moment)
            ).fetchall()
            if rows:
                ids=[int(row["id"]) for row in rows]
                marks=",".join("?" for _ in ids)
                connection.execute(f"UPDATE reminders SET status='fired' WHERE id IN ({marks})",ids)
        return list(rows)
