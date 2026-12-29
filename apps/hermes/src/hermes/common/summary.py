import contextlib
from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum, auto
from zoneinfo import ZoneInfo

import polars as pl
import streamlit as st
from argus.orchestrator.output_models import PipelineResponse
from argus.validators.base import SeverityLevel, ValidatorResult

from hermes.common.data import (
    ValidationData,
    get_validator_items,
    get_validator_messages,
    render_message_groups,
    severity_message_groups,
)
from hermes.common.docs import render_rule_help
from hermes.common.severity import (
    ACTIONABLE_ISSUES,
    SEVERITY_HELP,
    SEVERITY_ICON,
    SEVERITY_ORDER,
    SEVERITY_TINT,
    SEVERITY_TINT_KEY,
    VALIDATOR_CRITICAL_ISSUES,
    VALIDATOR_CRITICAL_ISSUES_HIDE_SUMMARY,
    build_severity_badge,
    sort_severities,
)
from hermes.config import (
    FOCUS_RULE_KEY,
    FOCUS_SEVERITY_KEY,
    RESULTS_PAGE,
)
from hermes.i18n import localise

# name of the md file
CRITICAL_ERRORS_RULE = "ArgusOrchestrator"


class CriticalIssuesType(StrEnum):
    ORCHESTRATOR_ERROR = auto()
    VALIDATOR_ERROR = auto()
    NONE = auto()


CRITICAL_MESSAGE_KEY = {
    CriticalIssuesType.ORCHESTRATOR_ERROR: "summary.critical_issues.orchestrator_errors",
    CriticalIssuesType.VALIDATOR_ERROR: "summary.critical_issues.validator_errors",
}


@dataclass(slots=True)
class CriticalIssues:
    severities: list[SeverityLevel] = field(default_factory=list)
    results: list[ValidatorResult] = field(default_factory=list)
    messages: list[str] = field(default_factory=list)


def render_critical_issues(results: PipelineResponse) -> CriticalIssuesType:
    """Builds one card per rule where the rule result is reported as
    a an entry VALIDATOR_CRITICAL_FAILURES

    If a rule is run multiple times and reports critical failures
    the messages are consolidated.

    """

    # turn results into a dict of rules, results and messages
    critical_validator_responses: dict[str, CriticalIssues] = {}
    return_type: CriticalIssuesType = CriticalIssuesType.NONE
    validator_items = get_validator_items(results)
    for severity, validator in validator_items:
        if validator.result not in VALIDATOR_CRITICAL_ISSUES:
            continue
        elif validator.result in VALIDATOR_CRITICAL_ISSUES_HIDE_SUMMARY:
            return_type = CriticalIssuesType.ORCHESTRATOR_ERROR
        elif validator.result in VALIDATOR_CRITICAL_ISSUES:
            return_type = CriticalIssuesType.VALIDATOR_ERROR

        entry = critical_validator_responses.setdefault(validator.name, CriticalIssues())
        if severity not in entry.severities:
            entry.severities.append(severity)
        result_name = validator.result
        if result_name not in entry.results:
            entry.results.append(result_name)
        for message in get_validator_messages(
            validator, [SeverityLevel.ADMIN_ERROR, SeverityLevel.ERROR]
        ):
            if message not in entry.messages:
                entry.messages.append(message)

    # only display the section if there are issues
    if not critical_validator_responses:
        return return_type

    # sort the responses
    critical_validator_responses_sorted = sorted(
        critical_validator_responses.items(),
        key=lambda keyvals: (
            min(SEVERITY_ORDER.index(severity) for severity in keyvals[1].severities),
            -len(keyvals[1].messages),
        ),
    )

    with st.container(border=True, key="container-critical"):
        title_col, help_col = st.columns([8, 2], vertical_alignment="center")
        _ = title_col.subheader(f"{localise('summary.critical_title')}", icon="🚨")
        with (
            help_col,
            st.container(horizontal=True, horizontal_alignment="right"),
        ):
            render_rule_help(CRITICAL_ERRORS_RULE, "summary.about", icon="❔")

        if return_type is not CriticalIssuesType.NONE:
            _ = st.markdown(f"**⚠️ {localise(CRITICAL_MESSAGE_KEY[return_type])}**")

        _ = st.markdown(
            f"{
                localise(
                    'summary.critical_description', count=len(critical_validator_responses_sorted)
                )
            }"
        )

        # build the cards
        for rule_name, entry in critical_validator_responses_sorted:
            icons = " · ".join(build_severity_badge(severity) for severity in entry.severities)
            heading = f"{icons} **{rule_name}**"
            render_summary_card(
                heading,
                rule_name,
                f"failure_details_{rule_name}",
                [(entry.severities[0], entry.messages)] if entry.messages else [],
                f"{localise('summary.validator_no_messages')}",
                entry.results,
            )
    return return_type


def to_local(timestamp: str, dt_format: str = "%Y-%m-%d %H:%M:%S") -> str:
    dt = datetime.fromisoformat(timestamp)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=UTC)
    tz_name = st.session_state.get("user_tz")
    if tz_name:
        try:
            return dt.astimezone(ZoneInfo(tz_name)).strftime(dt_format)
        except Exception:  # noqa: S110
            pass
    return dt.strftime(dt_format)


def render_summary(data: ValidationData) -> None:
    """Render the full results summary: status banner, context line, KPI strip,
    validator-failure section, per-rule roll-up, and passed-checks paragraph."""

    css = "\n".join(
        f".st-key-{SEVERITY_TINT_KEY[sev]} {{ background: rgba({rgb}, 0.12); "
        f"border-color: rgba({rgb}, 0.35); border-radius: 0.75rem; }}"
        for sev, rgb in SEVERITY_TINT.items()
    )
    _ = st.markdown(
        f"""<style>
        {css}
        [data-testid="stMetric"] {{align-items: center !important;
        text-align: center !important;}}
        .st-key-container-critical {{
            border: 2px solid #FF4B4B !important;
            border-radius: 0.5rem;
            background-color: rgba(255, 75, 75, 0.05);
            box-shadow: 0 1px 4px rgba(255, 75, 75, 0.15);
        }}</style>""",
        unsafe_allow_html=True,
    )

    results = data.response

    #  context line
    metadata = results.metadata
    validated_at = ""
    if metadata.validation_date:
        with contextlib.suppress(ValueError):
            validated_at = to_local(metadata.validation_date)

    _ = st.subheader(f"{localise('summary.summary_title')}", text_alignment="center", divider=False)
    _ = st.caption(
        f"**{localise('summary.caption_file')}:** {metadata.file_name} · "
        + f"**{localise('summary.caption_programme')}:** {metadata.programme_type} · "
        + f"**{localise('summary.caption_output')}:** {metadata.output_type} · "
        + f"**{localise('summary.caption_validated')}:** {validated_at}",
        text_alignment="center",
    )
    st.divider()
    #  counts grouped by result severity
    frame = data.validators_frame
    actionable_rows = frame.filter(
        pl.col("severity").is_in([severity.value for severity in ACTIONABLE_ISSUES])
    )
    actionable_rules = set(actionable_rows["rule"].to_list())
    passed_rules = sorted(
        set(
            frame.filter(
                (pl.col("severity") == "passed") & (~pl.col("rule").is_in(actionable_rules))
            )["rule"].to_list()
        )
    )

    critical_issue_type = render_critical_issues(results)

    if critical_issue_type is not CriticalIssuesType.NONE:
        st.divider()

    #  KPI strip
    kpi_order = [
        SeverityLevel.ERROR,
        SeverityLevel.WARNING,
    ]

    grouped = actionable_rows.group_by("severity").agg(pl.col("failed_checks").sum())
    failed_counts = dict(zip(grouped["severity"], grouped["failed_checks"], strict=False))
    metric_values = {**failed_counts, "passed": len(passed_rules)}

    if critical_issue_type == CriticalIssuesType.NONE:
        kpi_order.append(SeverityLevel.PASSED)

    if SeverityLevel.ADMIN_ERROR in failed_counts:
        kpi_order.insert(0, SeverityLevel.ADMIN_ERROR)

    with st.container():
        metric_columns = st.columns(len(kpi_order))
        for column, severity in zip(metric_columns, kpi_order, strict=False):
            with column.container(key=SEVERITY_TINT_KEY[severity], border=True):
                st.markdown(
                    SEVERITY_ICON[severity],
                    unsafe_allow_html=True,
                    text_alignment="center",
                    help=localise(SEVERITY_HELP[severity]),
                )
                st.metric(
                    label="severity",
                    value=f"{metric_values.get(severity.value, 0):,}",
                    label_visibility="collapsed",
                )
                if st.button(
                    f"{localise('summary.view_details_button')}",
                    key=f"kpi_severity_{severity.value}",
                    use_container_width=True,
                    icon=":material/arrow_forward:",
                    icon_position="right",
                ):
                    st.session_state[FOCUS_SEVERITY_KEY] = severity
                    st.switch_page(RESULTS_PAGE)
    st.space()
    #  failing validators and issue roll-up
    render_issue_summary(frame, results)

    # show passed checks
    if passed_rules and critical_issue_type == CriticalIssuesType.NONE:
        _ = st.markdown(
            f"*{localise('summary.count_passed', count=len(passed_rules))} ✅"
            + f" ({', '.join(passed_rules)}).*"
        )


def render_summary_card(
    heading: str,
    rule_name: str,
    button_key: str,
    message_groups: list[tuple[SeverityLevel, list[str]]],
    empty_caption: str,
    response_result: list[ValidatorResult] | None = None,
) -> None:
    """Bordered card with a heading, the rule's help button, and a button that
    opens the results page filtered to the rule."""
    with st.container(border=True):
        heading_column, help_column, link_column = st.columns(
            [4, 1.5, 1.5], vertical_alignment="center"
        )
        _ = heading_column.markdown(heading)
        with help_column:
            if response_result is not None and set(response_result).issubset(
                VALIDATOR_CRITICAL_ISSUES
            ):
                # display the orchestrator errors md file for critical errors
                render_rule_help(CRITICAL_ERRORS_RULE, "docs.about_error")
            else:
                render_rule_help(rule_name)

        with link_column:
            if st.button(
                f"{localise('summary.view_details_button')}",
                key=button_key,
                use_container_width=True,
                icon=":material/arrow_forward:",
                icon_position="right",
            ):
                st.session_state[FOCUS_RULE_KEY] = rule_name
                st.switch_page(RESULTS_PAGE)
        render_message_groups(message_groups, empty_caption)


def render_issue_summary(data: pl.DataFrame, results: PipelineResponse) -> None:
    """Builds an issues summary table. Has one row per rule which consolidates
    all the issues, severities generated by that rule. only lists
    ACTIONABLE_ISSUES severities

    Contains a row selection option which reveals more details below the table

    """

    # check if there are any issues to display
    actionable_validator_responses = data.filter(
        pl.col("severity").is_in([severity.value for severity in ACTIONABLE_ISSUES])
    )
    if actionable_validator_responses.height == 0:
        return

    consolidate_issues_df = (
        actionable_validator_responses.group_by("rule")
        .agg(
            pl.col("failed_checks").sum().alias("failed_checks"),
            pl.col("issues").sum().alias("issues_found"),
            pl.col("severity").min().alias("most_severe"),
            pl.col("severity").unique().alias("severities"),
        )
        .sort("most_severe", "rule")
    )

    # join severities for the issues
    severity_labels = [
        " ".join(
            SEVERITY_ICON[severity]
            for severity in sort_severities(SeverityLevel(value) for value in values)
        )
        for values in consolidate_issues_df["severities"].to_list()
    ]

    # issues to display
    display_df = (
        consolidate_issues_df.with_columns(pl.Series("severity_label", severity_labels))
        .select(
            ["rule", "severity_label", "failed_checks", "issues_found", "most_severe", "severities"]
        )
        .with_row_index("_row")
    )

    # display issues
    selection = st.dataframe(
        display_df.drop("_row", "most_severe", "severities"),
        width="stretch",
        hide_index=True,
        selection_mode="single-row",
        on_select="rerun",
        key="issue_summary_selection",
        column_config={
            "rule": st.column_config.TextColumn("Rule", width="large"),
            "severity_label": st.column_config.TextColumn("Severity"),
            "failed_checks": st.column_config.NumberColumn("Failed Checks"),
            "issues_found": st.column_config.NumberColumn("Issues Found"),
        },
    )

    # check if a row is selected
    selected_rows = selection.get("selection", {}).get("rows", [])
    if not selected_rows:
        _ = st.caption(f"{localise('summary.select_summary')}")
        return

    # display the details of the selected row
    picked = display_df.row(int(selected_rows[0]), named=True)
    severities = sort_severities(SeverityLevel(value) for value in picked["severities"])
    icon = f"{build_severity_badge(severities[0])} " if len(severities) == 1 else ""
    heading = (
        f"{icon} **{picked['rule']}** — "
        f"{picked['failed_checks']} failed check(s), {picked['issues_found']} issue(s)"
    )
    render_summary_card(
        heading,
        picked["rule"],
        "issue_summary_drilldown",
        severity_message_groups(results, picked["rule"]),
        f"{localise('summary.rule_no_messages')}",
    )
