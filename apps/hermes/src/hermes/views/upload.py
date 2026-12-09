"""Validate a dataset — uploader plus inline results summary on one page."""

import streamlit as st

from hermes.common.data import (
    SESSION_KEY,
    load_session_results,
    run_pipeline,
)
from hermes.common.summary import render_summary
from hermes.config import (
    RESULTS_PAGE,
)
from hermes.i18n import _, current_locale

st.title(_("upload.title"))

# get validation input details
input_column_1, input_column_2 = st.columns(2)
with input_column_1:
    programme_type = st.selectbox(
        _("upload.programme_dropdown.title"),
        ("JMMI", "Other"),
        index=None,
        placeholder=_("upload.programme_dropdown.placeholder"),
    )

with input_column_2:
    output_type = st.selectbox(
        _("upload.output_dropdown.title"),
        ("Dataset", "Analysis"),
        index=None,
        placeholder=_("upload.output_dropdown.placeholder"),
    )
uploaded_file = st.file_uploader(_("upload.file_upload.title"), type=["xls", "xlsx"])
run_validation = st.button(
    _("upload.file_upload.button"),
    type="primary",
    disabled=all([uploaded_file is None or output_type is None or programme_type is None]),
)

# run the validation process
if (
    run_validation
    and uploaded_file is not None
    and output_type is not None
    and programme_type is not None
):
    with st.spinner(_("upload.file_upload.spinner"), width="stretch", show_time=True):
        st.session_state[SESSION_KEY] = run_pipeline(
            uploaded_file.getvalue(),
            uploaded_file.name,
            programme_type,
            output_type,
            current_locale(),
        )

# print the summary

stored_results = load_session_results()

if stored_results is not None:
    render_summary(stored_results)
    with st.bottom:
        if st.button(
            _("upload.view_all_results"),
            use_container_width=True,
            icon=":material/arrow_forward:",
            icon_position="right",
        ):
            st.switch_page(RESULTS_PAGE)
else:
    st.info(_("upload.no_file"))
