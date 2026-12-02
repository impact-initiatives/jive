from collections.abc import Iterable
from functools import lru_cache

from argus.validators.base import SeverityLevel, ValidatorResult
from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    jive_version: str = Field(alias="JIVE_VERSION", default="Not Specified")
    jive_documentation: dict[str, dict[str, str]] = Field(
        default_factory=dict, alias="JIVE_DOCUMENTATION"
    )
    fallback_locale: str = "en"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Load settings once per process; subsequent calls return the same object."""
    return Settings()


#: Path of the results page, opened by the drill-down buttons on the summary page.
RESULTS_PAGE = "pages/results.py"
#: Written on the summary page when a rule is selected; read and popped by
#: the results page to pre-filter the rules widget.
FOCUS_RULE_KEY = "results_focus_rule"

SEVERITY_ORDER: list[SeverityLevel] = [
    SeverityLevel.ADMIN_ERROR,
    SeverityLevel.ERROR,
    SeverityLevel.WARNING,
    SeverityLevel.INFO,
    SeverityLevel.ADMIN_INFO,
    SeverityLevel.PASSED,
]
ACTIONABLE_ISSUES: list[SeverityLevel] = [
    SeverityLevel.ADMIN_ERROR,
    SeverityLevel.ERROR,
    SeverityLevel.WARNING,
]
SEVERITY_ICON: dict[SeverityLevel, str] = {
    SeverityLevel.ADMIN_ERROR: "🔥 Admin Error",
    SeverityLevel.ERROR: "❌ Error",
    SeverityLevel.WARNING: "⚠️ Warning",
    SeverityLevel.INFO: "ℹ️ Info",
    SeverityLevel.ADMIN_INFO: "ℹ️ Admin Info",
    SeverityLevel.PASSED: "✅ Passed",
}
SEVERITY_BADGE_COLOR: dict[SeverityLevel, str] = {
    SeverityLevel.ERROR: "red",
    SeverityLevel.ADMIN_ERROR: "violet",
    SeverityLevel.WARNING: "orange",
    SeverityLevel.INFO: "gray",
    SeverityLevel.ADMIN_INFO: "gray",
    SeverityLevel.PASSED: "green",
}
SEVERITY_HELP: dict[SeverityLevel, str] = {
    SeverityLevel.ADMIN_ERROR: "Application errors or schema design errors. Report these errors.",
    SeverityLevel.ERROR: "Critical errors from the validation process related to the dataset that"
    + " should be reviewed and addressed.",
    SeverityLevel.WARNING: "Warnings from the validation process. Review and evaluate.",
    SeverityLevel.INFO: "Information for user awareness.",
    SeverityLevel.ADMIN_INFO: "Information about internal processes that could be useful for"
    + " investigations/debugging.",
    SeverityLevel.PASSED: "Validation rule that passed without any errors or warnings.",
}
VALIDATOR_CRITICAL_ISSUES: frozenset[ValidatorResult] = frozenset(
    {
        ValidatorResult.MISSING_COMPONENTS,
        ValidatorResult.ORCHESTRATOR_ERROR,
    }
)
_RESULT_BUCKETS: list[tuple[SeverityLevel, str]] = [
    (SeverityLevel.ADMIN_ERROR, "admin_errors"),
    (SeverityLevel.ERROR, "errors"),
    (SeverityLevel.WARNING, "warnings"),
    (SeverityLevel.INFO, "info"),
    (SeverityLevel.ADMIN_INFO, "admin_info"),
    (SeverityLevel.PASSED, "passed"),
]


# --- severity model --------------------------------------------------------------


#: Validator-level outcomes that get their own section on the summary page.
#: (severity, PipelineResponse attribute) pairs covering every result bucket.
def sort_severities(severities: Iterable[SeverityLevel]) -> list[SeverityLevel]:
    """Sort severities into SEVERITY_ORDER order."""
    return sorted(severities, key=SEVERITY_ORDER.index)


def build_severity_badge(severity: SeverityLevel, extra_text: str | None = None) -> str:
    """Markdown badge for one severity, with optional extra text inside it."""
    color = SEVERITY_BADGE_COLOR[severity]
    label = f"{SEVERITY_ICON[severity]} {extra_text}" if extra_text else SEVERITY_ICON[severity]
    return f":{color}-badge[{label}]"
