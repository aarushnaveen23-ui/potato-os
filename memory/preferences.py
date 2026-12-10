class LocalPreferences:
    """Non-secret preferences stored in the local SQLite database."""
    def __init__(self,database,username):
        self.db=database
        self.prefix=f"user:{username}:"
    def get(self,name,default=""):
        return self.db.get_preference(self.prefix+name,default)
    def set(self,name,value):
        key=str(name)
        if not key.replace("_","").isalnum(): raise ValueError("Invalid preference name.")
        self.db.set_preference(self.prefix+key,str(value)[:1000])
