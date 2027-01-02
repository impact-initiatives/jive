"""Reference page listing all validation-rule documentation by section."""

import re

import streamlit as st

from hermes.common.docs import build_rules_index, load_readme, load_rule_document, rule_display
from hermes.common.severity import (
    build_severity_list,
)
from hermes.i18n import localise

# --- overview readme

readme = load_readme()
if readme:
    title, body = rule_display("", load_readme())
    title = f"# {title} \n"
    _ = st.markdown(f"{title}{body}")


build_severity_list()


# --- search
def clear_search() -> None:
    st.session_state["rules_search_filter"] = ""


search_column, clear_column = st.columns([5, 1], vertical_alignment="bottom")
with search_column:
    search_text = st.text_input(
        localise("rules.search"),
        placeholder=localise("rules.search.placeholder"),
        key="rules_search_filter",
        persist_state="session",
    )
with clear_column:
    st.button(
        localise("rules.search.clear"),
        on_click=clear_search,
        disabled=not search_text,
        use_container_width=True,
    )

index = build_rules_index()
if not index:
    _ = st.info(f"{localise('rules.not_found')}")
    st.stop()

total_rules = sum(len(v) for v in index.values())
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
    _ = st.info(f"{localise('rules.search_not_found', search_text=search_text)}")
    st.stop()


if search_text:
    shown = sum(len(v) for v in visible_documentation_sections.values())
    st.caption(f"{shown} of {total_rules} rules match “{search_text}”")
else:
    st.caption(f"{total_rules} rules in {len(index)} sections")

# --- table of contents

table_of_contents = []
for folder, matched_documentation in visible_documentation_sections.items():
    title, anchor = section_display(folder)
    table_of_contents.append(f"- [{title}](#{anchor})")
    for title, _body in matched_documentation:
        table_of_contents.append(f"  - [{title}](#{build_heading_link(title)})")
_ = st.markdown("\n".join(table_of_contents))

# --- sections

for folder, matched_documentation in visible_documentation_sections.items():
    title, anchor = section_display(folder)
    _ = st.header(title, anchor=anchor)
    _name, readme_body = rule_display(title, load_readme(folder))
    if readme_body:
        _ = st.markdown(readme_body)
    for title, body in matched_documentation:
        with st.container(border=True):
            _ = st.subheader(title, anchor=build_heading_link(title))
            _ = st.markdown(body) if body else st.caption(f"{localise('rules.rule_not_found')}")
