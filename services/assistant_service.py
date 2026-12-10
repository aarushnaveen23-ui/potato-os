from brain.assistant import AssistantBrain
from brain.gemini_client import GeminiClient

class AssistantService:
    def __init__(self,api_key,model,timeout=60):
        self.client=GeminiClient(api_key,model,timeout)
        self.brain=AssistantBrain(self.client)
    def answer(self,history,device_context=""):
        return self.brain.answer(history,device_context)
    def transcribe(self,audio_bytes):
        return self.client.transcribe_audio(audio_bytes)
