from pathlib import Path

from jive_i18n.i18n import I18nService

i18n = I18nService(domain="messages", localedir=Path(__file__).parent / "locales")


def translate(key: str, **kwargs: str | int | float) -> str:
    return i18n.translate(key, **kwargs)
