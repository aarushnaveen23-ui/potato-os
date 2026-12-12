from brain.agent import PotatoAgent
from models.commands import ActionType


class FakeGemini:
    def __init__(self):
        self.messages = None
        self.instruction = None

    def generate(self, messages, system_instruction):
        self.messages = messages
        self.instruction = system_instruction
        return "POTATO test answer"


def test_agent_routes_supported_pc_actions_locally():
    action = PotatoAgent.route_pc_command("open notepad")
    assert action is not None
    assert action.action_type == ActionType.OPEN_APP
    assert action.target == "notepad"


def test_agent_uses_app_owned_orchestration_and_gemini_client():
    client = FakeGemini()
    agent = PotatoAgent(client)
    answer = agent.respond(
        [{"role": "user", "content": "Write a Python hello world program"}],
        device_summary="Windows desktop",
    )
    assert answer == "POTATO test answer"
    assert client.messages[-1]["content"].startswith("Write a Python")
    assert "POTATO" in client.instruction
    assert "Windows desktop" in client.instruction


def test_private_context_is_only_included_when_explicitly_passed():
    client = FakeGemini()
    agent = PotatoAgent(client)
    agent.respond([{"role": "user", "content": "Summarize my notes"}])
    assert "PRIVATE-ONLY-SAMPLE" not in client.instruction
    agent.respond(
        [{"role": "user", "content": "Summarize my notes"}],
        approved_local_context="[User approved file excerpt] PRIVATE-ONLY-SAMPLE",
    )
    assert "PRIVATE-ONLY-SAMPLE" in client.instruction
