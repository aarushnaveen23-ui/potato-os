from datetime import datetime,timezone

class AuditLog:
    def __init__(self,database): self.db=database
    def record(self,username,action,detail):
        self.db.write_audit(username,action,detail,datetime.now(timezone.utc).isoformat())
