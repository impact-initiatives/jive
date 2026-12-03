import re
from functools import cache
from importlib import resources
from importlib.resources.abc import Traversable

import streamlit as st

from hermes.config import get_settings
from hermes.i18n import current_locale

settings = get_settings()


RULES_README_NAME = "readme.md"
_FIRST_HEADING = re.compile(r"^##\s+(.+?)\s*$", re.MULTILINE)
VALIDATORS_FOLDER = "validators"
_RULES_DIR = resources.files("argus") / "../docs"


def _find_rule_documentation(rule_name: str, locale: str) -> list[Traversable]:
    """All locations one locale might hold a rule's document in: the validators
    root, then every section subdirectory."""
    validators_dir = _RULES_DIR / locale / VALIDATORS_FOLDER
    candidates = [validators_dir / f"{rule_name}.md"]
    candidates.extend(
        directory / f"{rule_name}.md"
        for directory in validators_dir.iterdir()
        if directory.is_dir()
    )
    return candidates


@cache
def _load_rule_document(rule_name: str, locale: str) -> str | None:
    """Cached document lookup for one (rule, locale) pair."""
    for candidate in _find_rule_documentation(rule_name, locale):
        if candidate.is_file():
            return candidate.read_text(encoding="utf-8")
    return None


def load_rule_document(rule_name: str) -> str | None:
    """Load a rule's document in the current locale, falling back to the fallback locale."""
    locale = current_locale()
    doc = _load_rule_document(rule_name, locale)
    if doc is not None:
        return doc
    fallback = settings.fallback_locale
    return None if locale == fallback else _load_rule_document(rule_name, fallback)


def render_rule_help(rule_name: str) -> None:
    """'Adds a pop over button to display the rules documentation.
    Displays nothing when there is no documentation."""
    doc = load_rule_document(rule_name)
    if doc is None:
        return
    with st.popover("ℹ️ About this rule"):
        st.markdown(doc)


@cache
def _load_readme(locale: str, folder: str = "") -> str | None:
    """Cached readme lookup for one (locale, folder) pair."""
    validators_dir = _RULES_DIR / locale / VALIDATORS_FOLDER
    path = (
        validators_dir / folder / RULES_README_NAME
        if folder
        else validators_dir / RULES_README_NAME
    )
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError, NotADirectoryError:
        return None


def load_readme(folder: str = "") -> str | None:
    """Load a folder's readme in the current locale, falling back to the fallback locale."""
    locale = current_locale()
    readme = _load_readme(locale, folder)
    if readme is not None:
        return readme
    fallback = settings.fallback_locale
    return None if locale == fallback else _load_readme(fallback, folder)


@cache
def build_rules_index() -> dict[str, list[str]]:
    """Find all the validation rule documentation"""
    locale_root = _RULES_DIR / settings.fallback_locale / VALIDATORS_FOLDER
    index: dict[str, list[str]] = {}
    for entry in sorted(locale_root.iterdir(), key=lambda item: item.name):
        if entry.is_dir():
            names = sorted(
                child.name.removesuffix(".md")
                for child in entry.iterdir()
                if child.is_file()
                and child.name.endswith(".md")
                and child.name != RULES_README_NAME
            )
            if names:
                index[entry.name] = names
        elif entry.name.endswith(".md") and entry.name != RULES_README_NAME:
            index.setdefault("", []).append(entry.name.removesuffix(".md"))
    return index


def rule_display(name: str, document: str | None) -> tuple[str, str | None]:
    """Get name and document for a rule. If the document has its own heading
    that is returned as the title."""
    if not document:
        return name, document
    match = _FIRST_HEADING.search(document)
    if not match:
        return name, document
    title = match.group(1).strip()
    body = (document[: match.start()] + document[match.end() :]).lstrip("\n")
    return title, body
