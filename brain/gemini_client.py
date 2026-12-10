import base64
import re
import requests
from core.config import GEMINI_BASE_URL,DEFAULT_MODEL

class GeminiError(RuntimeError): pass

class GeminiClient:
    """Gemini REST client: the sole AI provider used by POTATO OS."""
    def __init__(self,api_key,model=DEFAULT_MODEL,timeout=60):
        self.api_key=str(api_key).strip(); self.model=str(model).strip() or DEFAULT_MODEL
        self.timeout=max(15,min(180,int(timeout)))
        self.session=requests.Session()
        self.session.headers.update({"Content-Type":"application/json","x-goog-api-key":self.api_key,"User-Agent":"POTATO-OS/1.0"})

    def endpoint(self):
        if not self.api_key: raise GeminiError("Add your Gemini API key in Settings first.")
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,119}",self.model):
            raise GeminiError("Gemini model ID is invalid.")
        return f"{GEMINI_BASE_URL}/models/{self.model}:generateContent"

    @staticmethod
    def extract_text(data):
        candidates=data.get("candidates") or []
        if not candidates:
            reason=data.get("promptFeedback",{}).get("blockReason","")
            raise GeminiError(f"Gemini returned no response. {reason}".strip())
        text="".join(str(p.get("text","")) for p in candidates[0].get("content",{}).get("parts",[]))
        if not text.strip(): raise GeminiError("Gemini returned an empty response.")
        return text.strip()

    def post(self,body):
        try: response=self.session.post(self.endpoint(),json=body,timeout=(10,self.timeout))
        except requests.Timeout as exc: raise GeminiError("Gemini request timed out. Check internet and retry.") from exc
        except requests.RequestException as exc: raise GeminiError(f"Could not connect to Gemini: {exc}") from exc
        if response.status_code==429: raise GeminiError("Gemini rate limit reached. Wait briefly and retry.")
        if response.status_code in (401,403): raise GeminiError("Gemini rejected the API key. Check it in Google AI Studio.")
        if response.status_code>=500: raise GeminiError(f"Gemini service error ({response.status_code}).")
        try: data=response.json()
        except ValueError as exc: raise GeminiError(f"Unreadable Gemini response ({response.status_code}).") from exc
        if not response.ok: raise GeminiError(f"Gemini error {response.status_code}: {data.get('error',{}).get('message','Request failed')}")
        return data

    def generate(self,messages,system_instruction):
        contents=[]
        for item in messages[-20:]:
            role="model" if item.get("role") in {"assistant","model"} else "user"
            text=str(item.get("content",""))[:12_000]
            if text.strip(): contents.append({"role":role,"parts":[{"text":text}]})
        if not contents: raise GeminiError("There is no message to send.")
        data=self.post({"systemInstruction":{"parts":[{"text":system_instruction[:12_000]}]},"contents":contents,
                        "generationConfig":{"temperature":0.65,"maxOutputTokens":1400}})
        return self.extract_text(data)

    def transcribe_audio(self,wav_bytes):
        if not wav_bytes: raise GeminiError("No microphone audio was captured.")
        encoded=base64.b64encode(wav_bytes).decode("ascii")
        data=self.post({"contents":[{"role":"user","parts":[
          {"text":"Transcribe the spoken audio accurately. Return only the words spoken."},
          {"inline_data":{"mime_type":"audio/wav","data":encoded}}
        ]}],"generationConfig":{"temperature":0.1,"maxOutputTokens":500}})
        return self.extract_text(data)

    def test_connection(self):
        return self.generate([{"role":"user","content":"Reply with exactly: POTATO GEMINI CONNECTED"}],
                             "You are a connection test. Follow the user's instruction exactly.")
