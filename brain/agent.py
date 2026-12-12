"""POTATO's app-owned agent orchestration and desktop command routing.

The Python code owns memory/context preparation and deterministic tool routing.
Gemini is the remote language-reasoning engine; this module does not pretend to
contain a newly trained foundation model.
"""

from brain.assistant import AssistantBrain
from models.command_parser import parse_command


class PotatoAgent:
    def __init__(self, gemini_client):
        self.reasoner = AssistantBrain(gemini_client)

    @staticmethod
    def route_pc_command(text):
        """Return only a locally defined, allowlisted PC action."""
        return parse_command(text)

    def respond(self, history, device_summary="", approved_local_context=""):
        return self.reasoner.answer(history, device_summary, approved_local_context)

    def inspect_file(self, filename, content, question="Explain this file."):
        return self.reasoner.explain_file(filename, content, question)
