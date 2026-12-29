# order that severities should be displayed
from collections.abc import Iterable

import streamlit as st
from argus.validators.base import SeverityLevel, ValidatorResult

from hermes.i18n import localise

SEVERITY_ORDER: list[SeverityLevel] = [
    SeverityLevel.ADMIN_ERROR,
    SeverityLevel.ERROR,
    SeverityLevel.WARNING,
    SeverityLevel.INFO,
    SeverityLevel.ADMIN_INFO,
    SeverityLevel.PASSED,
]
# severitites to display on the summary page
ACTIONABLE_ISSUES: list[SeverityLevel] = [
    SeverityLevel.ADMIN_ERROR,
    SeverityLevel.ERROR,
    SeverityLevel.WARNING,
]
# icons for severities
SEVERITY_ICON: dict[SeverityLevel, str] = {
    SeverityLevel.ADMIN_ERROR: "🔥 Admin Error",
    SeverityLevel.ERROR: "❌ Error",
    SeverityLevel.WARNING: "⚠️ Warning",
    SeverityLevel.INFO: "ℹ️ Info",
    SeverityLevel.ADMIN_INFO: "ℹ️ Admin Info",
    SeverityLevel.PASSED: "✅ Passed",
}
# badge colour for severities
SEVERITY_BADGE_COLOR: dict[SeverityLevel, str] = {
    SeverityLevel.ERROR: "red",
    SeverityLevel.ADMIN_ERROR: "violet",
    SeverityLevel.WARNING: "orange",
    SeverityLevel.INFO: "gray",
    SeverityLevel.ADMIN_INFO: "gray",
    SeverityLevel.PASSED: "green",
}

# issues to display in the critical issues section on the summary page
VALIDATOR_CRITICAL_ISSUES: list[ValidatorResult] = [
    ValidatorResult.ORCHESTRATOR_ERROR,
    ValidatorResult.VALIDATOR_ERROR,
    ValidatorResult.MISSING_COMPONENTS,
]


VALIDATOR_CRITICAL_ISSUES_HIDE_SUMMARY: list[ValidatorResult] = [ValidatorResult.ORCHESTRATOR_ERROR]

RESULT_BUCKETS: list[tuple[SeverityLevel, str]] = [
    (SeverityLevel.ADMIN_ERROR, "admin_errors"),
    (SeverityLevel.ERROR, "errors"),
    (SeverityLevel.WARNING, "warnings"),
    (SeverityLevel.INFO, "info"),
    (SeverityLevel.ADMIN_INFO, "admin_info"),
    (SeverityLevel.PASSED, "passed"),
]

# severtiy descriptions
SEVERITY_HELP: dict[SeverityLevel, str] = {
    SeverityLevel.ADMIN_ERROR: "severity.admin_error",
    SeverityLevel.ERROR: "severity.error",
    SeverityLevel.WARNING: "severity.warning",
    SeverityLevel.INFO: "severity.info",
    SeverityLevel.ADMIN_INFO: "severity.admin_info",
    SeverityLevel.PASSED: "severity.passed",
}

SEVERITY_TINT = {
    SeverityLevel.ADMIN_ERROR: "109, 74, 255",  # violet
    SeverityLevel.ERROR: "255, 75, 75",  # red
    SeverityLevel.WARNING: "255, 165, 0",  # orange
    SeverityLevel.PASSED: "33, 195, 84",  # green
}
SEVERITY_TINT_KEY = {
    SeverityLevel.ADMIN_ERROR: "kpi-admin-error",
    SeverityLevel.ERROR: "kpi-error",
    SeverityLevel.WARNING: "kpi-warning",
    SeverityLevel.PASSED: "kpi-passed",
}


def sort_severities(severities: Iterable[SeverityLevel]) -> list[SeverityLevel]:
    """Sort severities into SEVERITY_ORDER order."""
    return sorted(severities, key=SEVERITY_ORDER.index)


def build_severity_badge(severity: SeverityLevel, extra_text: str | None = None) -> str:
    """Markdown badge for one severity, with optional extra text inside it.

    Args:
        severity (SeverityLevel): Argus validation result severity level
        extra_text (str | None, optional): text to add to badge. Defaults to None.

    Returns:
        str: streamlit badge string
    """
    color = SEVERITY_BADGE_COLOR[severity]
    label = f"{SEVERITY_ICON[severity]} {extra_text}" if extra_text else SEVERITY_ICON[severity]
    return f":{color}-badge[{label}]"


def build_severity_list(severity_filter: list[SeverityLevel] | None = None, heading: bool = True):
    if heading:
        _ = st.markdown(f"**{localise('rules.severities')}**")
    for severity in SEVERITY_ORDER:
        if severity_filter is None or severity in severity_filter:
            _ = st.markdown(
                f"{build_severity_badge(severity)} - {localise(SEVERITY_HELP[severity])}"
            )
