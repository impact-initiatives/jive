import io
import re
from typing import Any

import polars as pl
import streamlit as st
import xlsxwriter
from argus.validators.base import SeverityLevel, ValidationResult, ValidatorResponse

from hermes.common.data import (
    ValidationData,
    get_item_frame,
    get_validator_items,
    load_session_results,
)
from hermes.common.docs import render_rule_help
from hermes.common.severity import SEVERITY_ORDER, build_severity_badge, build_severity_list
from hermes.config import FOCUS_RULE_KEY, FOCUS_SEVERITY_KEY
from hermes.i18n import localise

_ = st.title(f"{localise('results.title')}")

validation_data: ValidationData | None = load_session_results()
if validation_data is None:
    _ = st.info(f"{localise('results.no_validation')}")
    st.stop()

# --- findings: one per validator, results grouped by their own severity

validator_responses = list(get_validator_items(validation_data.response))
if not validator_responses:
    _ = st.success(f"{localise('results.no_results')}")
    st.stop()

total_rows = sum(
    result.get_details_length()
    for _, validator in validator_responses
    for result in validator.details
)
_ = st.caption(
    f"{
        localise('results.summary', count_responses=len(validator_responses), total_rows=total_rows)
    }"
)

#  page filters

present_severities = {
    result.severity for _, validator in validator_responses for result in validator.details
} | {bucket for bucket, validator in validator_responses if not validator.details}
rule_options = sorted({validator.name for _bucket, validator in validator_responses})
severity_rank = {
    severity: index
    for index, severity in enumerate(SEVERITY_ORDER)
    if severity in present_severities
}

# default severities for filtering
default_severity = [
    severity for severity in severity_rank if severity not in ("passed", "admin_info", "info")
]

FILTER_WIDGET_KEYS = ("severity_filter", "rules_filter", "search_filter")


def _filter_default(key: str, fallback) -> dict[str, Any]:
    """Supply ``default`` only when the key has not been seeded in session state."""
    return {} if key in st.session_state else {"default": fallback}


# gets saved filters to maintain filters when chaning pages
for widget_key in FILTER_WIDGET_KEYS:
    saved_key = f"{widget_key}_saved"
    if widget_key not in st.session_state and saved_key in st.session_state:
        st.session_state[widget_key] = st.session_state[saved_key]


# rule selected from summary page
pending_rule = st.session_state.pop(FOCUS_RULE_KEY, None)
if pending_rule is not None and pending_rule in rule_options:
    st.session_state["rules_filter"] = [pending_rule]
    st.session_state["severity_filter"] = default_severity

pending_severity = st.session_state.pop(FOCUS_SEVERITY_KEY, None)
if pending_severity is not None and pending_severity in severity_rank:
    st.session_state["severity_filter"] = [pending_severity]
    st.session_state["rules_filter"] = []


# page filters
with st.container(horizontal=True, horizontal_alignment="right"):
    filter_col, help_col = st.columns([8, 2], vertical_alignment="bottom")
    with filter_col:
        severities = st.multiselect(
            f"{localise('results.severity_filter')}",
            options=list(severity_rank),
            key="severity_filter",
            args=("severity_filter",),
            persist_state="session",
            **_filter_default("severity_filter", default_severity),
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
search = st.text_input(
    f"{localise('results.search_filter')}",
    placeholder="e.g. column name…",
    key="search_filter",
    args=("search_filter",),
    persist_state="session",
)

filtered_severities = set(severities)
filtered_rules = set(rules) if rules else None
filter_search_pattern = f"(?i){re.escape(search)}" if search else None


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

if visible_validator_responses:
    excel_buffer = io.BytesIO()
    workbook = xlsxwriter.Workbook(excel_buffer, {"in_memory": True})

    used_sheet_names: set[str] = set()

    def _unique_sheet_name(validator_name: str) -> str:
        """Excel sheet names: max 31 chars, no []:*?/\\ characters, must be unique."""
        cleaned = re.sub(r"[\[\]:*?/\\]", "_", validator_name)[:31] or "Sheet"
        base, suffix = cleaned, 0
        while cleaned.lower() in used_sheet_names:
            suffix += 1
            tag = f"~{suffix}"
            cleaned = f"{base[: 31 - len(tag)]}{tag}"
        used_sheet_names.add(cleaned.lower())
        return cleaned

    for (
        validator_index,
        validator_response,
        filtered_validator_response_groups,
    ) in visible_validator_responses:
        validator_frames: list[pl.DataFrame] = []

        if not any(results for _severity, results in filtered_validator_response_groups):
            validator_frames.append(
                pl.DataFrame(
                    {
                        # "rule": [validator.name],
                        "severity": [filtered_validator_response_groups[0][0]],
                    }
                )
            )
        else:
            for severity, results in filtered_validator_response_groups:
                for result in results:
                    identity = pl.DataFrame(
                        {
                            # "rule": [validator.name],
                            "severity": [severity],
                        }
                    ).with_columns(
                        pl.lit(result.message).alias("message"),
                        pl.lit(result.sheet_name or "").alias("sheet_name"),
                        pl.lit(result.column_name or "").alias("column_name"),
                    )
                    result_details_df = get_item_frame(
                        validation_data, validator_response, result, validator_index
                    )
                    validator_frames.append(
                        identity.join(result_details_df, how="cross")
                        if result_details_df is not None
                        else identity
                    )

        validator_frame = pl.concat(validator_frames, how="diagonal")
        _ = validator_frame.write_excel(
            workbook,
            worksheet=_unique_sheet_name(validator_response.name),
            autofilter=True,
            freeze_panes=(1, 0),
        )

    workbook.close()
    _ = excel_buffer.seek(0)
    _ = st.download_button(
        f"{localise('results.download')}",
        data=excel_buffer.getvalue(),
        file_name="hermes_validation_results.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
