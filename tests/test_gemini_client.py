import pytest
from brain.gemini_client import GeminiClient,GeminiError

def test_missing_api_key_fails_before_network():
    with pytest.raises(GeminiError,match="API key"):
        GeminiClient("").test_connection()

def test_invalid_model_is_rejected():
    with pytest.raises(GeminiError,match="model"):
        GeminiClient("placeholder-test-key-which-is-not-real","../model").test_connection()

def test_response_text_parser():
    data={"candidates":[{"content":{"parts":[{"text":"Potato "},{"text":"ready"}]}}]}
    assert GeminiClient.extract_text(data)=="Potato ready"
