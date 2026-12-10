from importlib import resources

import streamlit as st

from hermes.common.docs import load_readme

_ = st.markdown(
    load_readme(
        base_directory=resources.files("hermes") / "../docs",
        root_folder="",
        file_name="programme_documentation.md",
    )
)
