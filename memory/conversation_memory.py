class ConversationMemory:
    def __init__(self,repository): self.repository=repository
    def remember(self,role,text): self.repository.add(role,text)
    def history_for_gemini(self): return self.repository.history(16)
    def start_new(self,title="New conversation"): return self.repository.start(title)
