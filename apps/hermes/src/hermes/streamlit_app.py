import logging
import sys
from pathlib import Path

import streamlit as st

# for deployments to posit
_HERE = Path(__file__).resolve()

for _base in (
    _HERE.parents[1],  # src/ in both layouts
    _HERE.parents[4] / "common",  # monorepo: ../../common/*/src
    _HERE.parents[2] / "vendor",  # bundle: <root>/vendor/*/src
):
    if not _base.is_dir():
        continue
    for _src in sorted(_base.glob("*/src")):
        if _src.is_dir() and str(_src) not in sys.path:
            sys.path.append(str(_src))

from hermes.config import get_settings  # noqa: E402
from hermes.i18n import LANGUAGE_KEY, _  # noqa: E402

settings = get_settings()

logging.getLogger("fastexcel.types.dtype").setLevel(level=logging.ERROR)


st.set_page_config(
    page_title="Hermes - A Frontend for Argus Data Validation",
    layout="wide",
)

page = st.navigation(
    {
        "Validator": [
            st.Page("pages/upload.py", title="Validate a Dataset", default=True),
            st.Page("pages/results.py", title="Validation Results"),
        ],
        "Resources": [
            st.Page("pages/about.py", title="About"),
            st.Page("pages/validation_rules.py", title="Validation Rules"),
            st.Page("pages/programme_documentation.py", title="Programme Documentation"),
        ],
    }
)

LOCALES = {"en": "English"}  # , "fr": "Français"}

st.sidebar.selectbox(
    label=_("sidebar.language"),
    options=list(LOCALES),
    format_func=lambda locale: LOCALES[locale],
    key=LANGUAGE_KEY,
)

st.sidebar.markdown(f"Version: {settings.jive_version}")


page.run()
