import io
from collections.abc import Generator
from typing import Any, NamedTuple

import polars as pl
import streamlit as st
from argus.orchestrator.output_models import PipelineResponse
from argus.orchestrator.validation_pipeline import ValidationPipeline
from argus.validators.base import SeverityLevel, ValidationResult, ValidatorResponse

from hermes.common.severity import (
    ACTIONABLE_ISSUES,
    RESULT_BUCKETS,
    SEVERITY_ORDER,
    build_severity_badge,
    sort_severities,
)

"""
Code for running argus, restructuring the results to support display and caching
"""


class ValidationData(NamedTuple):
    """Everything derived from one validated file, built once and reused."""

    response: PipelineResponse
    validators_frame: pl.DataFrame
    #: (validator position in the response, index within that validator's details), dataframe
    item_frames: dict[tuple[int, int], pl.DataFrame | None]


VALIDATOR_SCHEMA = {
    "severity": pl.String,
    "rule": pl.String,
    "result": pl.String,
    "failed_checks": pl.Int64,
    "issues": pl.Int64,
    "messages": pl.String,
}

SESSION_KEY = "validation_results"


def get_validator_items(
    response: PipelineResponse,
) -> Generator[tuple[SeverityLevel, ValidatorResponse]]:
    """get ``(severity, validator)`` for every validator, in severity order."""
    for severity, attribute in RESULT_BUCKETS:
        for validator in getattr(response, attribute):
            yield severity, validator


def build_validator_response_summary(response: PipelineResponse) -> pl.DataFrame:
    """Builds a summary of each validation response and its related checks."""
    rows = []
    for severity, validator_response in get_validator_items(response):
        if not validator_response.details:
            rows.append(
                {
                    "severity": severity.value,
                    "rule": validator_response.name,
                    "result": str(validator_response.result),
                    "failed_checks": 1,
                    "issues": 1,
                    "messages": "",
                }
            )
            continue
        for result in validator_response.details:
            rows.append(
                {
                    "severity": result.severity.value,
                    "rule": validator_response.name,
                    "result": str(validator_response.result),
                    "failed_checks": 1,
                    "issues": result.get_details_length(),
                    "messages": result.message,
                }
            )
    return pl.DataFrame(rows, schema=VALIDATOR_SCHEMA).with_columns(
        pl.col("severity").cast(pl.Enum([severity.value for severity in SEVERITY_ORDER]))
    )


def _expand_details(details: dict[str, Any] | None) -> dict[str, list[str]]:
    """Turn one item's details dict into columns for a detail dataframe

    Non-empty list values expand to one row per element (a column of
    row-level findings); everything else — scalars, None, and empty
    lists — becomes a single cell holding its string representation.
    Columns may therefore have different lengths, which _pad_columns
    evens out afterwards.
    """
    columns: dict[str, list[str]] = {}
    if not details:
        return columns
    for key, value in details.items():
        if isinstance(value, list) and value:
            columns[key] = [str(element) if element is not None else "" for element in value]
        else:
            columns[key] = [str(value)]
    return columns


def _pad_columns(columns: dict[str, list[str]]) -> dict[str, list[str]]:
    """Pad all columns to the same height so they can form a DataFrame.
    Having different heights is unlikely given how argus works but just here for saftey"""
    height = max(len(values) for values in columns.values())
    return {key: values + [""] * (height - len(values)) for key, values in columns.items()}


def _drop_empty_columns(frame: pl.DataFrame) -> pl.DataFrame:
    """Drop columns whose every value is null or blank."""
    keep = [
        name
        for name in frame.columns
        if frame[name].null_count() + frame[name].eq("").sum() != frame.height
    ]
    return frame.select(keep) if keep else frame


def build_result_frame(item: ValidationResult) -> pl.DataFrame | None:
    """Expand one ValidationResult's details into a detail dataframe (or None)."""
    columns = _expand_details(item.details)
    if not columns:
        return None
    frame = pl.DataFrame(_pad_columns(columns)).with_columns(pl.all().cast(pl.String))
    return _drop_empty_columns(frame)


@st.cache_data(show_spinner=False)
def run_pipeline(
    file_bytes: bytes, file_name: str, programme_type: str, output_type: str, locale: str
) -> ValidationData:
    """Runs the argus pipeline.
    Results are restructured and cached."""
    buffer = io.BytesIO(file_bytes)
    buffer.name = file_name
    response = ValidationPipeline().run_all(
        filepath=buffer, programme_type=programme_type, output_type=output_type, locale=locale
    )
    item_frames: dict[tuple[int, int], pl.DataFrame | None] = {}
    for validator_index, (_severity, validator) in enumerate(get_validator_items(response)):
        for result_index, result in enumerate(validator.details):
            item_frames[(validator_index, result_index)] = build_result_frame(result)
    return ValidationData(response, build_validator_response_summary(response), item_frames)


def get_validator_index(data: ValidationData, validator: ValidatorResponse) -> int | None:
    """Position of ``validator`` in ``data.response``, matched by identity."""
    for index, (_severity, candidate) in enumerate(get_validator_items(data.response)):
        if candidate is validator:
            return index
    return None


def get_item_frame(
    data: ValidationData,
    validator: ValidatorResponse,
    result: ValidationResult,
    validator_index: int | None = None,
) -> pl.DataFrame | None:
    """The precomputed detail frame for one result, or None.

    Matches by identity: within a session the results page
    reads the objects stored under SESSION_KEY.
    """
    if validator_index is None:
        validator_index = get_validator_index(data, validator)
        if validator_index is None:
            return None
    for result_index, candidate in enumerate(validator.details):
        if candidate is result:
            return data.item_frames.get((validator_index, result_index))
    return None


def get_result_items(
    response: PipelineResponse,
) -> Generator[tuple[SeverityLevel, ValidatorResponse, ValidationResult]]:
    """Yield ``(severity, validator, result)`` per ValidationResult."""
    for _bucket, validator in get_validator_items(response):
        for result in validator.details:
            yield result.severity, validator, result


def get_validator_messages(
    validator: ValidatorResponse, severity_filter: list[SeverityLevel] | None = None
) -> list[str]:
    """Gets all validator response messages from details."""
    messages: list[str] = []
    for result in validator.details:
        if (
            result.message
            and result.message not in messages
            and (
                (severity_filter is not None and result.severity in severity_filter)
                or severity_filter is None
            )
        ):
            messages.append(result.message)
    return messages


def render_message_groups(
    message_groups: list[tuple[SeverityLevel, list[str]]], empty_caption: str
) -> None:
    """Messages grouped by severity. group labels shown only when a rule
    contains multiple severities, so a single-severity card doesn't repeat
    what its heading already states."""
    if not message_groups:
        _ = st.caption(empty_caption)
        return
    single_severity = len(message_groups) == 1
    for severity, messages in message_groups:
        if not single_severity:
            _ = st.markdown(f"{build_severity_badge(severity)}")
        if len(messages) == 1:
            _ = st.markdown(messages[0])
        else:
            _ = st.markdown("\n".join(f"- {message}" for message in messages))


def severity_message_groups(
    results: PipelineResponse, rule_name: str
) -> list[tuple[SeverityLevel, list[str]]]:
    """Deduplicated messages of one rule per ACTIONABLE severity,
    in SEVERITY_ORDER order; severities without messages are omitted."""
    groups: dict[SeverityLevel, list[str]] = {}
    for severity, validator, result in get_result_items(results):
        if validator.name != rule_name or severity not in ACTIONABLE_ISSUES:
            continue
        messages = groups.setdefault(severity, [])
        if result.message and result.message not in messages:
            messages.append(result.message)
    return [(severity, groups[severity]) for severity in sort_severities(groups.keys())]


def load_session_results() -> ValidationData | None:
    """The validated data stored by the validation page, or None."""
    return st.session_state.get(SESSION_KEY)
