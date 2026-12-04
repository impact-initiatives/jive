"""Reference page listing all validation-rule documentation by section."""

import re

import streamlit as st
from argus.validators.base import SeverityLevel

from hermes.common.docs import build_rules_index, load_readme, load_rule_document, rule_display
from hermes.config import SEVERITY_ORDER, build_severity_badge
from hermes.i18n import _

# severtiy descriptions
SEVERITY_HELP: dict[SeverityLevel, str] = {
    SeverityLevel.ADMIN_ERROR: _("severity.admin_error"),
    SeverityLevel.ERROR: _("severity.error"),
    SeverityLevel.WARNING: _("severity.warning"),
    SeverityLevel.INFO: _("severity.info"),
    SeverityLevel.ADMIN_INFO: _("severity.admin_info"),
    SeverityLevel.PASSED: _("severity.passed"),
}

# --- overview readme

readme = load_readme()
if readme:
    st.markdown(readme)


st.markdown(f"**{_('rules.severities')}**")
for severity in SEVERITY_ORDER:
    st.markdown(f"{build_severity_badge(severity)} - {SEVERITY_HELP[severity]}")

# --- search

search_text = st.text_input(f"{_('rules.search')}", placeholder="e.g. rule name…")

index = build_rules_index()
if not index:
    st.info(f"{_('rules.not_found')}")
    st.stop()

# --- filtering


def build_heading_link(text: str) -> str:
    """Build anchor-safe heading links ."""
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def search_rule(rule_name: str, document: str | None, search_text: str) -> bool:
    """Search the rule name and its text. Returns true if a match is found
    or if there is no search to do."""
    if not search_text:
        return True
    pattern = f"(?i){re.escape(search_text)}"
    return bool(re.search(pattern, rule_name) or (document and re.search(pattern, document)))


def section_display(folder: str) -> tuple[str, str]:
    """Display the title with anchor link for a section,
    Uses the heading from the directories readme if found.
    Else the heading is the folder name.

    Args:
        folder (str): docs folder for the section

    Returns:
        tuple[str, str]: (display title, anchor)
    """
    fallback = folder.title() if folder else "General"
    title, _ = rule_display(fallback, load_readme(folder))
    return title, build_heading_link(folder or "general")


# search documentation based on filters
visible_documentation_sections: dict[str, list[tuple[str, str | None]]] = {}
for folder, names in sorted(index.items()):
    matched_documentation = []
    for name in names:
        document = load_rule_document(name)
        title, body = rule_display(name, document)
        if search_rule(name, document, search_text):
            matched_documentation.append((title, body))
    if matched_documentation:
        visible_documentation_sections[folder] = matched_documentation

if search_text and not visible_documentation_sections:
    st.info(f"{_('rules.search_not_found', search_text=search_text)}")
    st.stop()

# --- table of contents

table_of_contents = []
for folder, matched_documentation in visible_documentation_sections.items():
    title, anchor = section_display(folder)
    table_of_contents.append(f"- [{title}](#{anchor})")
    for title, _body in matched_documentation:
        table_of_contents.append(f"  - [{title}](#{build_heading_link(title)})")
st.markdown("\n".join(table_of_contents))

# --- sections

for folder, matched_documentation in visible_documentation_sections.items():
    title, anchor = section_display(folder)
    st.header(title, anchor=anchor)
    _name, readme_body = rule_display(title, load_readme(folder))
    if readme_body:
        st.markdown(readme_body)
    st.divider()
    for title, body in matched_documentation:
        st.subheader(title, anchor=build_heading_link(title))
        if body:
            st.markdown(body)
        else:
            st.caption(f"{_('rules.rule_not_found')}")
        st.divider()
