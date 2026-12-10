from pathlib import Path

import streamlit as st
from jive_i18n.i18n import I18nService

from hermes.config import get_settings

settings = get_settings()
LANGUAGE_KEY = "language"

i18n = I18nService(domain="messages", localedir=Path(__file__).parent / "locales")


def current_locale() -> str:
    """The locale chosen in the sidebar, or the default."""
    return st.session_state.get(LANGUAGE_KEY, settings.fallback_locale)


def translate(key: str, **kwargs: str | int | float) -> str:
    """Translate a message key in the current locale."""
    token = i18n.set_locale(current_locale())
    try:
        return i18n.translate(key, **kwargs)
    finally:
        i18n.reset_locale(token)
