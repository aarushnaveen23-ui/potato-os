from brain.prompts import build_system_instruction

class AssistantBrain:
    def __init__(self,client): self.client=client
    def answer(self,history,device_summary=""):
        return self.client.generate(history,build_system_instruction(device_summary))
    def explain_file(self,filename,content,question="Explain this file."):
        safe_name=str(filename).replace("\\","/").split("/")[-1][:120]
        prompt=f"User-selected file: {safe_name}\nQuestion: {str(question)[:1000]}\n\nRead-only excerpt:\n{str(content)[:60_000]}"
        return self.client.generate([{"role":"user","content":prompt}],build_system_instruction())
