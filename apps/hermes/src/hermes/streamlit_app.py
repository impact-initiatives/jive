import sys
from pathlib import Path

import streamlit as st

# for deployments to posit
_HERE = Path(__file__).resolve()

_bases = [_HERE.parents[1]]  # src/ that holds hermes (both layouts)
for _extra in (
    _HERE.parents[4] / "common",  # monorepo workspace packages
    _HERE.parents[2] / "app",
):  # bundle: app workspace packages
    if _extra.is_dir():
        _bases.extend(sorted(_extra.glob("*/src")))

for _src in _bases:
    if _src.is_dir() and str(_src) not in sys.path:
        sys.path.insert(0, str(_src))

from hermes.config import get_settings  # noqa: E402
from hermes.i18n import (  # noqa: E402
    LANGUAGE_KEY,
    current_locale,
    localise,
)
from hermes.logs import get_logger  # noqa: E402

# just for setting the logging config.
logger = get_logger("hermes")

settings = get_settings()


st.set_page_config(page_title=localise("project.title"), layout="wide", page_icon="👁️")

page = st.navigation(
    {
        localise("project.validator_group"): [
            st.Page("views/upload.py", title=localise("project.upload_page"), default=True),
            st.Page("views/results.py", title=localise("project.results_page")),
        ],
        localise("project.resources_group"): [
            st.Page("views/validation_rules.py", title=localise("project.rules_page")),
            st.Page(
                page=f"https://impact-initiatives.github.io/jive/{current_locale()}/argus/guides/other-datasets-requirements/",
                title=localise("project.other_datasets_page"),
                icon=":material/open_in_new:",
            ),
            st.Page(
                page=f"https://impact-initiatives.github.io/jive/{current_locale()}/hermes/guides/how-to-validate-a-dataset/",
                title=localise("project.about_page"),
                icon=":material/open_in_new:",
            ),
        ],
    }
)

LOCALES = {"en": "English", "fr": "Français - AI"}

_ = st.sidebar.selectbox(
    label=f"🌏 {localise('sidebar.language')}",
    options=list(LOCALES),
    format_func=lambda locale: LOCALES[locale],
    key=LANGUAGE_KEY,
    help=localise("sidebar.language.help"),
)

_ = st.sidebar.divider()
_ = st.sidebar.link_button(
    label=localise("sidebar.report_issue"),
    url="https://github.com/impact-initiatives/jive/issues",
    use_container_width=True,
    on_click="ignore",
    icon=":material/open_in_new:",
    icon_position="right",
)
_ = st.sidebar.caption(f"*Version: {settings.jive_version}*")


page.run()
