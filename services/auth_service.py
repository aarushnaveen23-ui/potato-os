import hashlib,hmac,re,secrets,time
from datetime import datetime,timezone

class AuthenticationError(ValueError): pass
class AccountLocked(AuthenticationError): pass

class AuthService:
    ITERATIONS=310_000
    MAX_ATTEMPTS=5
    LOCK_SECONDS=300
    def __init__(self,database): self.db=database
    @property
    def has_accounts(self): return self.db.user_count()>0
    @staticmethod
    def validate_username(username):
        value=str(username or "").strip()
        if not re.fullmatch(r"[A-Za-z0-9_. -]{3,24}",value):
            raise AuthenticationError("Username must be 3–24 letters, numbers, spaces, dots, _ or -.")
        return value
    @staticmethod
    def validate_password(password):
        value=str(password or "")
        if len(value)<8: raise AuthenticationError("Password must contain at least 8 characters.")
        if len(value)>128: raise AuthenticationError("Password must be no longer than 128 characters.")
        return value
    @classmethod
    def derive(cls,password,salt):
        return hashlib.pbkdf2_hmac("sha256",password.encode("utf-8"),salt,cls.ITERATIONS,dklen=32)
    def register(self,username,password):
        name=self.validate_username(username); value=self.validate_password(password)
        salt=secrets.token_bytes(16); digest=self.derive(value,salt)
        try:
            self.db.execute("INSERT INTO users(username,salt,password_hash,created_at) VALUES(?,?,?,?)",
                            (name,salt,digest,datetime.now(timezone.utc).isoformat()))
        except Exception as exc:
            if "UNIQUE" in str(exc).upper(): raise AuthenticationError("That username already exists.") from exc
            raise
        return name
    def authenticate(self,username,password):
        name=self.validate_username(username)
        row=self.db.fetch_one("SELECT id,username,salt,password_hash,failed_attempts,locked_until FROM users WHERE username=? COLLATE NOCASE",(name,))
        if not row:
            self.derive(str(password)[:128],secrets.token_bytes(16))
            raise AuthenticationError("Username or password is incorrect.")
        now=time.time()
        if float(row["locked_until"])>now:
            left=int(float(row["locked_until"])-now)
            raise AccountLocked(f"Too many attempts. Try again in about {max(1,left//60+1)} minute(s).")
        actual=self.derive(str(password)[:128],bytes(row["salt"]))
        valid=len(str(password))<=128 and hmac.compare_digest(actual,bytes(row["password_hash"]))
        if valid:
            self.db.execute("UPDATE users SET failed_attempts=0,locked_until=0 WHERE id=?",(row["id"],))
            return str(row["username"])
        count=int(row["failed_attempts"])+1
        locked=now+self.LOCK_SECONDS if count>=self.MAX_ATTEMPTS else 0
        self.db.execute("UPDATE users SET failed_attempts=?,locked_until=? WHERE id=?",(0 if locked else count,locked,row["id"]))
        if locked: raise AccountLocked("Too many incorrect attempts. Login is paused for 5 minutes.")
        raise AuthenticationError("Username or password is incorrect.")
