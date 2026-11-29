"""Entrypoint of the Hermes Streamlit app.

The bootstrap block below lets the app run from a plain checkout of the monorepo, as on
Posit Connect Cloud: it only installs ``requirements.txt`` and supports neither local nor
editable packages. It makes the in-repo packages (hermes, argus, jive_logging, jive_i18n)
importable from their sources, and points argus to ``common/argus_schemas``, whatever the
working directory. Installed packages (``uv sync``, Docker) keep precedence.

The working directory must not be changed: Streamlit resolves ``st.Page`` paths from the
main script path as it was given on the command line, which may be relative.
"""

import os
import sys
from pathlib import Path

# streamlit_app.py -> hermes -> src -> hermes -> apps -> <repo root>
_REPO_ROOT = Path(__file__).resolve().parents[4]
for _src in (_REPO_ROOT / "apps/hermes/src", *sorted((_REPO_ROOT / "common").glob("*/src"))):
    if _src.is_dir() and str(_src) not in sys.path:
        sys.path.append(str(_src))
if (_REPO_ROOT / "common/argus_schemas").is_dir():
    os.environ.setdefault("ARGUS_SCHEMAS_DIR", str(_REPO_ROOT / "common/argus_schemas"))

import logging  # noqa: E402

import streamlit as st  # noqa: E402

from hermes.config import get_settings  # noqa: E402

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

st.sidebar.markdown(f"Version: {settings.jive_version}")


page.run()
