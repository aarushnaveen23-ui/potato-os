import keyring

class CredentialStore:
    """Gemini key stored via the operating system's credential vault."""
    SERVICE_NAME="POTATO-OS-Gemini"
    def save_gemini_key(self,username,api_key):
        value=str(api_key or "").strip()
        if len(value)<20: raise ValueError("That Gemini API key looks too short.")
        keyring.set_password(self.SERVICE_NAME,username,value)
    def get_gemini_key(self,username):
        return keyring.get_password(self.SERVICE_NAME,username) or ""
    def delete_gemini_key(self,username):
        try: keyring.delete_password(self.SERVICE_NAME,username)
        except keyring.errors.PasswordDeleteError: pass
    def is_available(self):
        try: return keyring.get_keyring().priority>0
        except Exception: return False
