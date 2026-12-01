from askdocs.config import settings
from askdocs.llm import build_model


def test_settings_loaded() -> None:
    assert settings.deepseek_model == "deepseek-flash"
    assert settings.deepseek_api_key


def test_model_builds() -> None:
    model = build_model()
    assert model.model == "deepseek-flash"
