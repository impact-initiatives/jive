from argus.validators.base import SeverityLevel, ValidatorResult

ACTIONABLE_SEVERITY: list[SeverityLevel] = [
    SeverityLevel.ADMIN_ERROR,
    SeverityLevel.ERROR,
    SeverityLevel.WARNING,
]
SEVERITY_ORDER: list[SeverityLevel] = [
    SeverityLevel.ADMIN_ERROR,
    SeverityLevel.ERROR,
    SeverityLevel.WARNING,
    SeverityLevel.INFO,
    SeverityLevel.ADMIN_INFO,
    SeverityLevel.PASSED,
]
SEVERITY_RANK: dict[str, int] = {
    severity.value: index for index, severity in enumerate(SEVERITY_ORDER)
}
# icons for severities
SEVERITY_ICON: dict[SeverityLevel, str] = {
    SeverityLevel.ADMIN_ERROR: "🔥 Admin Error",
    SeverityLevel.ERROR: "❌ Error",
    SeverityLevel.WARNING: "⚠️ Warning",
    SeverityLevel.INFO: "ℹ️ Info",
    SeverityLevel.ADMIN_INFO: "ℹ️ Admin Info",
    SeverityLevel.PASSED: "✅ Passed",
}
SEVERITY_DISPLAY = {
    severity: (SEVERITY_ICON[severity], SEVERITY_RANK[severity.value])
    for severity in SEVERITY_ORDER
}
RESULT_BUCKETS: list[tuple[SeverityLevel, str]] = [
    (SeverityLevel.ADMIN_ERROR, "admin_errors"),
    (SeverityLevel.ERROR, "errors"),
    (SeverityLevel.WARNING, "warnings"),
    (SeverityLevel.INFO, "info"),
    (SeverityLevel.ADMIN_INFO, "admin_info"),
    (SeverityLevel.PASSED, "passed"),
]
CRITICAL_RESULTS = [
    ValidatorResult.ORCHESTRATOR_ERROR,
    ValidatorResult.VALIDATOR_ERROR,
    ValidatorResult.MISSING_COMPONENTS,
]
CRITICAL_SEVERITIES = [SeverityLevel.ADMIN_ERROR, SeverityLevel.ERROR]
