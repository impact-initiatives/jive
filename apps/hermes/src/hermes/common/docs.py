import re
from functools import cache
from importlib import resources
from importlib.resources.abc import Traversable
from pathlib import Path

import streamlit as st

from hermes.config import get_settings
from hermes.i18n import current_locale, translate

settings = get_settings()


RULES_README_NAME = "readme.md"
_FIRST_HEADING = re.compile(r"^##\s+(.+?)\s*$", re.MULTILINE)
VALIDATORS_FOLDER = "validators"
_ARGUS_RULES_DIR = resources.files("argus") / "../docs"


def _find_documents(
    locale_dir: Path | Traversable,
    *,
    file_name: str,
    folder: str = "",
    search_subdirs: bool = False,
) -> list[Traversable]:
    """All locations one locale might hold a document in: its normal path,
    plus (optionally) every section subdirectory."""
    target = locale_dir / folder / file_name if folder else locale_dir / file_name
    candidates = [target]
    if search_subdirs:
        candidates.extend(
            directory / file_name for directory in locale_dir.iterdir() if directory.is_dir()
        )
    return candidates


@cache
def _load_markdown(
    locale: str,
    base_directory: Path | Traversable,
    root_folder: str,
    file_name: str,
    folder: str = "",
    search_subdirs: bool = False,
) -> str | None:
    """Cached document lookup for one (locale, path parameters) combination."""
    locale_dir = base_directory / locale / root_folder
    for candidate in _find_documents(
        locale_dir, file_name=file_name, folder=folder, search_subdirs=search_subdirs
    ):
        try:
            return candidate.read_text(encoding="utf-8")
        except FileNotFoundError, NotADirectoryError:
            continue
    return None


def _load_localised(**path_params: str | Path | bool | Traversable) -> str | None:
    """Load a document in the current locale, falling back to the fallback locale."""
    locale = current_locale()
    document = _load_markdown(locale, **path_params)
    if document is not None:
        return document
    return (
        None
        if locale == settings.fallback_locale
        else _load_markdown(settings.fallback_locale, **path_params)
    )


def load_rule_document(rule_name: str) -> str | None:
    """Load a rule's document in the current locale, falling back to the fallback locale."""
    return _load_localised(
        base_directory=_ARGUS_RULES_DIR,
        root_folder=VALIDATORS_FOLDER,
        file_name=f"{rule_name}.md",
        search_subdirs=True,
    )


def load_readme(
    folder: str = "",
    base_directory: Path | Traversable = _ARGUS_RULES_DIR,
    root_folder: str = VALIDATORS_FOLDER,
    file_name: str = RULES_README_NAME,
) -> str | None:
    """Load a folder's readme in the current locale, falling back to the fallback locale."""
    return _load_localised(
        base_directory=base_directory,
        root_folder=root_folder,
        file_name=file_name,
        folder=folder,
    )


def render_rule_help(rule_name: str, label: str = "docs.about", icon: str = "ℹ️") -> None:
    """'Adds a pop over button to display the rules documentation.
    Displays nothing when there is no documentation."""
    doc = load_rule_document(rule_name)
    if doc is None:
        return
    with st.popover(f"{icon} {translate(label)}"):
        _ = st.markdown(doc)


@cache
def build_rules_index(root_folder: str = VALIDATORS_FOLDER) -> dict[str, list[str]]:
    """Find all the validation rule documentation"""
    locale_root = _ARGUS_RULES_DIR / settings.fallback_locale / root_folder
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
