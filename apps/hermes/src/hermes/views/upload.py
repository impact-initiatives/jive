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
from hermes.i18n import current_locale, localise

if not st.session_state.get("user_tz") and st.context.timezone:
    st.session_state["user_tz"] = st.context.timezone

# get validation input details
with st.container(border=True):
    _ = st.title(localise("upload.title"), text_alignment="center")
    programme_column, output_column = st.columns(2)
    with programme_column:
        programme_type = st.selectbox(
            localise("upload.programme_dropdown.title"),
            ("JMMI", "Other"),
            index=None,
            placeholder=localise("upload.programme_dropdown.placeholder"),
            help=localise("upload.programme_dropdown.help"),
            persist_state="session",
            key="programme_type_key",
        )

    with output_column:
        output_type = st.selectbox(
            localise("upload.output_dropdown.title"),
            ("Dataset", "Analysis"),
            index=None,
            placeholder=localise("upload.output_dropdown.placeholder"),
            persist_state="session",
            key="output_type_key",
        )
    uploaded_file = st.file_uploader(localise("upload.file_upload.title"), type=["xls", "xlsx"])
    run_validation = st.button(
        localise("upload.file_upload.button"),
        type="primary",
        disabled=all([uploaded_file is None or output_type is None or programme_type is None]),
        width="stretch",
        help=localise("upload.no_file"),
    )


loading_slot = st.empty()
results_slot = st.empty()

with st.skeleton(height=100):
    if (
        run_validation
        and uploaded_file is not None
        and output_type is not None
        and programme_type is not None
    ):
        with (
            st.spinner(localise("upload.file_upload.spinner"), width="stretch", show_time=True),
            loading_slot.container(),
        ):
            results_slot.empty()
            run_pipeline.clear()
            st.session_state[SESSION_KEY] = run_pipeline(
                uploaded_file.getvalue(),
                uploaded_file.name,
                programme_type,
                output_type,
                current_locale(),
            )
        loading_slot.empty()

    stored_results = load_session_results()

with results_slot.container():
    if stored_results is not None:
        render_summary(stored_results)
    else:
        _ = st.info(localise("upload.no_file"))

if stored_results is not None:
    with st.bottom:
        if st.button(
            localise("upload.view_all_results"),
            use_container_width=True,
            icon=":material/arrow_forward:",
            icon_position="right",
        ):
            st.switch_page(RESULTS_PAGE)
