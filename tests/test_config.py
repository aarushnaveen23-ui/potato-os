from core.config import DEFAULT_MODEL,AppConfig

def test_default_model_is_a_gemini_3_flash_lite_model():
    assert DEFAULT_MODEL=="gemini-3.5-flash-lite"

def test_environment_configuration_has_reasonable_timeout(monkeypatch):
    monkeypatch.setenv("POTATO_REQUEST_TIMEOUT","5")
    assert AppConfig.from_environment().timeout==15
