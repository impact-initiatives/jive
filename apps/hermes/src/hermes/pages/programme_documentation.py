import streamlit as st

from hermes.config import get_settings
from hermes.i18n import _

settings = get_settings()

st.title(f"{_('programme.title')}")
st.markdown(f"{_('programme.description')}")
st.divider()

# loads readmes and other markdown files stored in argus docs
for key, value in settings.jive_documentation.items():
    st.subheader(key)
    for ikey, ivalue in value.items():
        st.markdown(f"[{ikey}]({ivalue})")
