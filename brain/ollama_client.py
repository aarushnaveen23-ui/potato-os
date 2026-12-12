import re
import requests


class LocalModelError(RuntimeError):
    pass


class OllamaClient:
    """Local reasoning client. It sends prompts only to Ollama on localhost."""
    def __init__(self, model, base_url="http://127.0.0.1:11434", timeout=180):
        self.model = str(model or "").strip()
        self.base_url = str(base_url).rstrip("/")
        self.timeout = max(15, min(600, int(timeout)))
        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json", "User-Agent": "POTATO-OS/local-brain"})
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._:/-]{0,119}", self.model):
            raise LocalModelError("Enter the exact model name shown by 'ollama list' in Settings.")

    def installed_models(self):
        try:
            response = self.session.get(self.base_url + "/api/tags", timeout=(3, 10))
            response.raise_for_status()
            data = response.json()
        except requests.RequestException as exc:
            raise LocalModelError("Ollama is not running on this PC. Install and start Ollama first.") from exc
        except ValueError as exc:
            raise LocalModelError("Ollama returned an unreadable model list.") from exc
        return [str(item.get("name") or item.get("model") or "") for item in data.get("models", [])]

    def test_connection(self):
        names = self.installed_models()
        if not any(name == self.model or name.split(":")[0] == self.model.split(":")[0] for name in names):
            installed = ", ".join(names[:12]) or "none"
            raise LocalModelError(
                f"Model '{self.model}' is not installed. Installed models: {installed}. "
                "Download your chosen model with Ollama, then try again."
            )
        return f"Local brain connected: {self.model}"

    def generate(self, messages, system_instruction):
        contents = [{"role": "system", "content": str(system_instruction)[:24000]}]
        for item in messages[-30:]:
            role = "assistant" if item.get("role") in {"assistant", "model"} else "user"
            content = str(item.get("content", ""))[:16000]
            if content.strip():
                contents.append({"role": role, "content": content})
        if len(contents) == 1:
            raise LocalModelError("There is no message to send.")
        try:
            response = self.session.post(
                self.base_url + "/api/chat",
                json={"model": self.model, "messages": contents, "stream": False,
                      "options": {"temperature": 0.55, "num_predict": 4096}},
                timeout=(5, self.timeout),
            )
            response.raise_for_status()
            data = response.json()
        except requests.Timeout as exc:
            raise LocalModelError("The local model took too long. Try a smaller model or shorter request.") from exc
        except requests.RequestException as exc:
            raise LocalModelError("Could not reach local Ollama. Check that it is running.") from exc
        except ValueError as exc:
            raise LocalModelError("The local model returned invalid data.") from exc
        answer = str((data.get("message") or {}).get("content") or "").strip()
        if not answer:
            raise LocalModelError("The local model returned an empty answer.")
        return answer
