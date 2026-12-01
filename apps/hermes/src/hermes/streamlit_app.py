import logging
import sys
from pathlib import Path

import streamlit as st

# for deployments to posit
_HERE = Path(__file__).resolve()

_bases = [_HERE.parents[1]]  # src/ that holds hermes (both layouts)
for _extra in (
    _HERE.parents[4] / "common",  # monorepo workspace packages
    _HERE.parents[2] / "vendor",
):  # bundle: vendored workspace packages
    if _extra.is_dir():
        _bases.extend(sorted(_extra.glob("*/src")))

for _src in _bases:
    if _src.is_dir() and str(_src) not in sys.path:
        sys.path.insert(0, str(_src))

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
