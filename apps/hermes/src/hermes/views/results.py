import io
import re
from typing import Any

import polars as pl
import streamlit as st
from argus.reports.constants import ACTIONABLE_SEVERITY, SEVERITY_ORDER, SEVERITY_RANK
from argus.reports.excel import build_readme_text, export_response_to_excel
from argus.validators.base import SeverityLevel, ValidationResult, ValidatorResponse

from hermes.common.data import (
    ValidationData,
    get_item_frame,
    get_validator_items,
    load_session_results,
)
from hermes.common.docs import render_rule_help
from hermes.common.severity import build_severity_badge, build_severity_list
from hermes.config import FOCUS_RULE_KEY, FOCUS_SEVERITY_KEY, get_settings
from hermes.i18n import localise

settings = get_settings()
FILTER_WIDGET_KEYS = ("severity_filter", "rules_filter", "search_filter")

_ = st.title(f"{localise('results.title')}")


def _filter_default(key: str, fallback) -> dict[str, Any]:
    """Supply ``default`` only when the key has not been seeded in session state."""
    return {} if key in st.session_state else {"default": fallback}


def clear_search() -> None:
    st.session_state["search_filter"] = ""


def search_data(data: pl.DataFrame, regex: str) -> bool:
    """Searches a dataframe for a regex pattern

    Args:
        data (pl.DataFrame): data to search
        regex (str): regex used for searching

    Returns:
        bool: returns true if the search found a match, else false
    """
    match_mask = pl.lit(False)
    for column in data.columns:
        match_mask = match_mask | pl.col(column).cast(pl.String).fill_null("").str.contains(regex)
    return data.filter(match_mask).height > 0


def search_validation_result(
    validator_index: int,
    validator_response: ValidatorResponse,
    validation_result: ValidationResult,
    regex: str,
) -> bool:
    """Searches the results message and data values of a validation result.

    Args:
        validator_response (ValidatorResponse): Response of a validation rule
        validation_result (ValidationResult): result within the ValidatorResponse to search
        regex (str): regex search pattern

    Returns:
        bool: returns true if a match is found, else false
    """
    if re.search(regex, validation_result.message):
        return True
    if validation_data is not None:
        frame = get_item_frame(
            validation_data, validator_response, validation_result, validator_index
        )
        return frame is not None and search_data(frame, regex)
    else:
        return False


validation_data: ValidationData | None = load_session_results()
if validation_data is None:
    _ = st.info(f"{localise('results.no_validation')}")
    st.stop()

# --- findings: one per validator, results grouped by their own severity

validator_responses = list(get_validator_items(validation_data.response))
if not validator_responses:
    _ = st.success(f"{localise('results.no_results')}")
    st.stop()


rule_options = sorted({validator.name for _bucket, validator in validator_responses})

# gets saved filters to maintain filters when chaning pages
for widget_key in FILTER_WIDGET_KEYS:
    saved_key = f"{widget_key}_saved"
    if widget_key not in st.session_state and saved_key in st.session_state:
        st.session_state[widget_key] = st.session_state[saved_key]


# rule, severity selected from summary page
pending_rule = st.session_state.pop(FOCUS_RULE_KEY, None)
if pending_rule is not None and pending_rule in rule_options:
    st.session_state["rules_filter"] = [pending_rule]
    st.session_state["severity_filter"] = ACTIONABLE_SEVERITY

pending_severity: SeverityLevel | None = st.session_state.pop(FOCUS_SEVERITY_KEY, None)
if pending_severity is not None and pending_severity in SEVERITY_RANK:
    st.session_state["severity_filter"] = [pending_severity]
    st.session_state["rules_filter"] = []

with st.container(border=True):
    # page filters
    with st.container(horizontal=True, horizontal_alignment="right"):
        filter_col, help_col = st.columns([8, 2], vertical_alignment="bottom")
        with filter_col:
            severities = st.multiselect(
                f"{localise('results.severity_filter')}",
                options=list(SEVERITY_RANK),
                key="severity_filter",
                args=("severity_filter",),
                persist_state="session",
                **_filter_default("severity_filter", ACTIONABLE_SEVERITY),
            )
        with help_col, st.popover(f"ℹ️ {localise('results.severity_filter.info')}"):
            build_severity_list(heading=False)

    rules = st.multiselect(
        f"{localise('results.rule_filter')}",
        options=rule_options,
        key="rules_filter",
        args=("rules_filter",),
        persist_state="session",
        **_filter_default("rules_filter", []),
    )
    search_column, clear_column = st.columns([5, 1], vertical_alignment="bottom")
    with search_column:
        search = st.text_input(
            f"{localise('results.search_filter')}",
            placeholder="e.g. column name…",
            key="search_filter",
            args=("search_filter",),
            persist_state="session",
        )
    with clear_column:
        st.button(
            localise("rules.search.clear"),
            on_click=clear_search,
            disabled=not search,
            use_container_width=True,
        )

    total_rows = sum(
        result.get_details_length()
        for _, validator in validator_responses
        for result in validator.details
    )
    _ = st.caption(
        f"{
            localise(
                'results.summary', count_responses=len(validator_responses), total_rows=total_rows
            )
        }"
    )

filtered_severities = set(severities)
filtered_rules = set(rules) if rules else None
filter_search_pattern = f"(?i){re.escape(search)}" if search else None


#  visible validators, in severity order

visible_validator_responses: list[
    tuple[
        int,
        ValidatorResponse,
        list[tuple[SeverityLevel, list[ValidationResult]]],
    ]
] = []
for validator_index, (bucket_severity, validator_response) in enumerate(validator_responses):
    if filtered_rules is not None and validator_response.name not in filtered_rules:
        continue

    # Group one validator's results by severity
    validator_response_groups: list[tuple[SeverityLevel, list[ValidationResult]]] = []
    group: dict[SeverityLevel, list[ValidationResult]] = {}
    if validator_response.details:
        for result in validator_response.details:
            group.setdefault(result.severity, []).append(result)
        validator_response_groups = list(group.items())
    else:
        validator_response_groups = [(bucket_severity, [])]

    name_match = (
        bool(re.search(filter_search_pattern, validator_response.name))
        if filter_search_pattern
        else False
    )

    # filter the responses based on the filters
    filtered_validator_response_groups = []
    for severity, results in validator_response_groups:
        if filtered_severities and severity not in filtered_severities:
            continue
        if (
            filter_search_pattern
            and not name_match
            and not any(
                search_validation_result(
                    validator_index, validator_response, result, filter_search_pattern
                )
                for result in results
            )
        ):
            continue
        filtered_validator_response_groups.append((severity, results))

    # sort the responses
    if filtered_validator_response_groups:
        filtered_validator_response_groups.sort(key=lambda group: SEVERITY_ORDER.index(group[0]))
        visible_validator_responses.append(
            (validator_index, validator_response, filtered_validator_response_groups)
        )

_ = st.markdown(f"{localise('results.search_result', count=len(visible_validator_responses))}")

# Display the results. one expander per validator, messages labelled with their severity

for (
    validator_index,
    validator_response,
    filtered_validator_response_groups,
) in visible_validator_responses:
    severity_summary = " ".join(
        build_severity_badge(severity, f"({len(results)})")
        if results
        else build_severity_badge(severity)
        for severity, results in filtered_validator_response_groups
    )
    sheet_names = sorted(
        {
            result.sheet_name
            for _severity, results in filtered_validator_response_groups
            for result in results
            if result.sheet_name
        }
    )
    header_parts = [validator_response.name]
    if sheet_names:
        header_parts.append(", ".join(sheet_names))
    header_parts.append(severity_summary)
    with st.expander(
        " -- ".join(header_parts),
        expanded=(validator_response.name == pending_rule),
    ):
        render_rule_help(validator_response.name)
        if not any(results for _, results in filtered_validator_response_groups):
            _ = st.caption(
                f"{localise('results.response_no_details', result=validator_response.result.name)}"
            )
            continue
        for severity, results in filtered_validator_response_groups:
            # for each severity grouping in the parent
            for result in results:
                # for each result in the severity grouping
                _ = st.markdown(f"{build_severity_badge(severity)} — {result.message}")

                result_details_df = get_item_frame(
                    validation_data, validator_response, result, validator_index
                )
                if result_details_df is None:
                    _ = st.caption(f"{localise('results.result_no_details')}")
                else:
                    _ = st.dataframe(
                        result_details_df,
                        width="stretch",
                        hide_index=True,
                    )

#  export results
if st.session_state.get("excel_run_id") != validation_data.run_id:
    buffer = io.BytesIO()
    export_response_to_excel(
        validation_data.response,
        buffer,
        readme_text=build_readme_text(validation_data.response, version=settings.jive_version),
    )
    st.session_state["excel_run_id"] = validation_data.run_id
    st.session_state["excel_bytes"] = buffer.getvalue()

excel_bytes: bytes = st.session_state["excel_bytes"]
with st.bottom:
    _ = st.download_button(
        f"{localise('results.download')}",
        data=excel_bytes,
        file_name="hermes_validation_results.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True,
    )
